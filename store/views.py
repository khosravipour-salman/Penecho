from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.core.paginator import Paginator
from django.shortcuts import redirect, render
from django.conf import settings
import random
import json
import subprocess

from .models import Cart, CartItem, Category, Order, OrderItem, Product


FRAME_NAMES = [
    "frame-1.png",
    "frame-2.png",
    "frame-3.png",
    "frame-4.png",
]


def random_frame_order():
    remaining = {frame: 2 for frame in FRAME_NAMES}
    order = []

    def build(last_frame=None):
        if len(order) == 8:
            return True

        candidates = [frame for frame, count in remaining.items() if count > 0]
        random.shuffle(candidates)
        for frame in candidates:
            if frame == last_frame:
                continue

            remaining[frame] -= 1
            order.append(frame)
            if build(frame):
                return True
            order.pop()
            remaining[frame] += 1
        return False

    build()
    return order

def home(request):
    return render(request, 'store/home.html')


def contact(request):
    sent = request.method == "POST"
    return render(request, 'store/contact.html', {
        "phone": "۰۲۱-۸۸۴۴-۵۶۷۸",
        "email": "hello@pengo.example",
        "address": "تهران، خیابان ولیعصر، پلاک ۱۲۳، واحد ۴",
        "hours": "شنبه تا پنج‌شنبه، ۹:۰۰ تا ۱۸:۰۰",
        "sent": sent,
    })


def signup(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("home")
    else:
        form = UserCreationForm()
    return render(request, "store/signup.html", {"form": form})


def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            return redirect(request.GET.get("next") or "home")
    else:
        form = AuthenticationForm(request)
    return render(request, "store/login.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("home")


@login_required
def add_to_cart(request, slug):
    product = Product.objects.filter(slug=slug, is_active=True).first()
    if product is None or product.stock == 0:
        return redirect("products")

    quantity = int(request.POST.get("quantity", 1))
    quantity = min(max(1, quantity), product.stock)
    cart_item, created = CartItem.objects.get_or_create(
        cart=Cart.objects.get_or_create(user=request.user)[0],
        product=product,
        defaults={"quantity": 0},
    )
    cart_item.quantity = min(cart_item.quantity + quantity, product.stock)
    cart_item.save(update_fields=["quantity"])
    messages.success(request, "محصول به سبد خرید اضافه شد.")
    return redirect("cart")


@login_required
def update_cart(request, slug):
    if request.method == "POST":
        product = Product.objects.filter(slug=slug).first()
        if product:
            quantity = min(max(int(request.POST.get("quantity", 1)), 1), product.stock)
            cart_item = CartItem.objects.filter(
                cart__user=request.user,
                product=product,
            ).first()
            if cart_item:
                cart_item.quantity = quantity
                cart_item.save(update_fields=["quantity"])
    return redirect("cart")


@login_required
def remove_from_cart(request, slug):
    CartItem.objects.filter(cart__user=request.user, product__slug=slug).delete()
    return redirect("cart")


def persian_number(value):
    western = f"{value:,}"
    return western.translate(str.maketrans("0123456789,", "۰۱۲۳۴۵۶۷۸۹،"))


@login_required
def orders(request):
    user_orders = Order.objects.filter(user=request.user).prefetch_related("items")
    return render(request, "store/orders.html", {"orders": user_orders})


ZARINPAL_MERCHANT_ID = getattr(
    settings,
    "ZARINPAL_MERCHANT_ID",
    "00000000-0000-0000-0000-000000000000",
)
ZARINPAL_REQUEST_URL = "https://sandbox.zarinpal.com/pg/v4/payment/request.json"
ZARINPAL_VERIFY_URL = "https://sandbox.zarinpal.com/pg/v4/payment/verify.json"
ZARINPAL_STARTPAY_URL = "https://sandbox.zarinpal.com/pg/StartPay/"


def cart(request):
    items = []
    total = 0
    cart_items = []
    if request.user.is_authenticated:
        cart_items = CartItem.objects.filter(
            cart__user=request.user,
            product__is_active=True,
        ).select_related("product")
    for cart_item in cart_items:
        subtotal = cart_item.product.price * cart_item.quantity
        total += subtotal
        items.append({
            "product": cart_item.product,
            "quantity": cart_item.quantity,
            "subtotal": persian_number(subtotal),
        })
    return render(request, "store/cart.html", {
        "items": items,
        "total": persian_number(total),
    })


@login_required
def checkout(request):
    cart_items = CartItem.objects.filter(
        cart__user=request.user,
        product__is_active=True,
    ).select_related("product")
    items = []
    total = 0
    for cart_item in cart_items:
        subtotal = cart_item.product.price * cart_item.quantity
        total += subtotal
        items.append({
            "product": cart_item.product,
            "quantity": cart_item.quantity,
            "subtotal": persian_number(subtotal),
        })
    if not items:
        return redirect("cart")

    amount_iranian_rial = total * 10
    callback_url = request.build_absolute_uri("/checkout/callback/")
    payload = {
        "merchant_id": ZARINPAL_MERCHANT_ID,
        "amount": amount_iranian_rial,
        "description": "پرداخت آزمایشی سفارش پنکو",
        "callback_url": callback_url,
    }
    try:
        completed = subprocess.run(
            [
                "curl",
                "-sS",
                "--fail",
                "--max-time",
                "15",
                "-X",
                "POST",
                ZARINPAL_REQUEST_URL,
                "-H",
                "Content-Type: application/json",
                "--data-binary",
                "@-",
            ],
            input=json.dumps(payload),
            text=True,
            capture_output=True,
            timeout=20,
        )
        if completed.returncode != 0:
            raise RuntimeError(completed.stderr)
        result = json.loads(completed.stdout)
        authority = result.get("data", {}).get("authority")
        code = result.get("data", {}).get("code")
        if authority and code in (100, 101):
            request.session["zarinpal_authority"] = authority
            request.session["zarinpal_amount"] = amount_iranian_rial
            request.session.modified = True
            return redirect(ZARINPAL_STARTPAY_URL + authority)
    except (RuntimeError, subprocess.TimeoutExpired, json.JSONDecodeError):
        pass
    return render(request, "store/checkout_error.html", {
        "error": "ارتباط با درگاه آزمایشی زرین‌پال برقرار نشد.",
    })


@login_required
def checkout_callback(request):
    authority = request.GET.get("Authority")
    status = request.GET.get("Status")
    saved_authority = request.session.get("zarinpal_authority")
    amount = request.session.get("zarinpal_amount")

    if status != "OK" or authority != saved_authority or not amount:
        return render(request, "store/checkout_error.html", {
            "error": "پرداخت آزمایشی تکمیل نشد یا توسط شما لغو شد.",
        })

    payload = {
        "merchant_id": ZARINPAL_MERCHANT_ID,
        "amount": amount,
        "authority": authority,
    }
    try:
        completed = subprocess.run(
            [
                "curl",
                "-sS",
                "--fail",
                "--max-time",
                "15",
                "-X",
                "POST",
                ZARINPAL_VERIFY_URL,
                "-H",
                "Content-Type: application/json",
                "--data-binary",
                "@-",
            ],
            input=json.dumps(payload),
            text=True,
            capture_output=True,
            timeout=20,
        )
        if completed.returncode != 0:
            raise RuntimeError(completed.stderr)
        result = json.loads(completed.stdout)
        code = result.get("data", {}).get("code")
        if code in (100, 101):
            cart_items = list(CartItem.objects.filter(
                cart__user=request.user,
            ).select_related("product"))
            order = Order.objects.create(
                user=request.user,
                total_amount=amount,
                authority=authority,
                reference_id=str(result.get("data", {}).get("ref_id", "")),
                status=Order.STATUS_PAID,
            )
            for cart_item in cart_items:
                OrderItem.objects.create(
                    order=order,
                    product=cart_item.product,
                    product_name=cart_item.product.name,
                    unit_price=cart_item.product.price * 10,
                    quantity=cart_item.quantity,
                )
            CartItem.objects.filter(cart__user=request.user).delete()
            request.session.pop("zarinpal_authority", None)
            request.session.pop("zarinpal_amount", None)
            return render(request, "store/checkout_success.html")
    except (RuntimeError, subprocess.TimeoutExpired, json.JSONDecodeError):
        pass
    return render(request, "store/checkout_error.html", {
        "error": "تأیید پرداخت آزمایشی زرین‌پال ناموفق بود.",
    })

def products(request, category=None):
    def persian_number(value):
        western = f"{value:,}"
        return western.translate(str.maketrans("0123456789,", "۰۱۲۳۴۵۶۷۸۹،"))

    db_products = list(Product.objects.filter(is_active=True).prefetch_related("categories"))
    if db_products:
        product_items = []
        for product in db_products:
            product_items.append({
                "slug": product.slug,
                "name": product.name,
                "price": persian_number(product.price),
                "image": product.static_image,
                "image_url": product.image.url if product.image else "",
                "description": product.description,
            })
    else:
        product_items = [
            {"slug": "sakura-pen", "name": "روان‌نویس ساکورا", "price": "۱۴۰٬۰۰۰", "image": "04.png", "image_url": "", "description": "روان‌نویس روان و باکیفیت برای نوشتن، طراحی و ثبت یادداشت‌های روزانه."},
            {"slug": "sapi-scissors", "name": "قیچی ساپی", "price": "۲۲۰٬۰۰۰", "image": "03.png", "image_url": "", "description": "قیچی محکم و دقیق با تیغه مقاوم، مناسب کارهای کاغذی و مدرسه."},
            {"slug": "razi-liquid-glue", "name": "چسب مایع رازی", "price": "۱۴۰٬۰۰۰", "image": "02.png", "image_url": "", "description": "چسب مایع شفاف و کاربردی برای کارهای هنری، تحصیل و محل کار."},
            {"slug": "washi-tape", "name": "چسب کاغذی واشی - ۱۲ عددی", "price": "۱۲۵٬۰۰۰", "image": "01.png", "image_url": "", "description": "مجموعه چسب‌های تزئینی رنگی برای دفتر، جعبه هدیه و پروژه‌های خلاقانه."},
            {"slug": "magnet-20", "name": "آهنربا ۲۰ عددی", "price": "۳۵۰٬۰۰۰", "image": "07.png", "image_url": "", "description": "مجموعه آهنرباهای کاربردی برای تخته، دفتر و انجام فعالیت‌های آموزشی."},
            {"slug": "baseus-desk-lamp", "name": "چراغ مطالعه باسئوس", "price": "۳٬۱۸۰٬۰۰۰", "image": "08.png", "image_url": "", "description": "چراغ مطالعه کم‌مصرف و خوش‌ساخت برای فضای درس، مطالعه و محل کار."},
            {"slug": "deli-stapler", "name": "منگنه دلی", "price": "۳۹۰٬۰۰۰", "image": "06.png", "image_url": "", "description": "یک منگنه باکیفیت و سبک، مناسب برای منزل، مدرسه و محل کار. با دوام و طراحی ظریف."},
            {"slug": "48-color-pencil", "name": "مداد رنگی ۴۸ رنگ", "price": "۱٬۰۹۹٬۰۰۰", "image": "05.png", "image_url": "", "description": "جعبه مداد رنگی متنوع برای نقاشی، طراحی و فعالیت‌های هنری کودکان."},
        ]
    section_names = [
        "پر فروش‌ترین",
        "تحصیل و کودکان",
        "آموزش و ابزار",
        "هنر و خلاقیت",
        "نوشت‌افزار",
    ]
    category_slugs = {
        "tools": "آموزش و ابزار",
        "art": "هنر و خلاقیت",
        "writing": "نوشت‌افزار",
    }
    selected_category = category_slugs.get(category)
    if selected_category:
        section_names.remove(selected_category)
        section_names.insert(0, selected_category)

    sections = []
    for section_name in section_names:
        section_products = []
        for product, frame in zip(product_items, random_frame_order()):
            section_products.append({**product, "frame": frame})
        section_slug = {
            "پر فروش‌ترین": "bestsellers",
            "تحصیل و کودکان": "education",
            "آموزش و ابزار": "tools",
            "هنر و خلاقیت": "art",
            "نوشت‌افزار": "writing",
        }[section_name]
        sections.append({"title": section_name, "slug": section_slug, "products": section_products})
    return render(request, 'store/products.html', {"sections": sections})


def all_products(request):
    def persian_number(value):
        western = f"{value:,}"
        return western.translate(str.maketrans("0123456789,", "۰۱۲۳۴۵۶۷۸۹،"))

    product_queryset = Product.objects.filter(
        is_active=True
    ).prefetch_related("categories").order_by("name")
    paginator = Paginator(product_queryset, 16)
    page_obj = paginator.get_page(request.GET.get("page"))
    frame_names = random_frame_order()
    products = []
    for index, product in enumerate(page_obj.object_list):
        products.append({
            "slug": product.slug,
            "name": product.name,
            "price": persian_number(product.price),
            "image": product.static_image,
            "image_url": product.image.url if product.image else "",
            "description": product.description,
            "frame": frame_names[index % len(frame_names)],
        })
    return render(request, "store/products.html", {
        "all_products": products,
        "page_obj": page_obj,
        "paginator": paginator,
    })


def product_detail(request, slug, category=None):
    db_product = Product.objects.filter(slug=slug, is_active=True).first()
    if db_product:
        def persian_number(value):
            western = f"{value:,}"
            return western.translate(str.maketrans("0123456789,", "۰۱۲۳۴۵۶۷۸۹،"))
        product = {
            "slug": db_product.slug,
            "name": db_product.name,
            "price": persian_number(db_product.price),
            "image": db_product.static_image,
            "image_url": db_product.image.url if db_product.image else "",
            "description": db_product.description,
            "color": db_product.color,
            "details": db_product.details,
            "stock": db_product.stock,
        }
    else:
        from django.http import Http404
        raise Http404
    category_names = {
        "bestsellers": "پرفروش‌ترین",
        "education": "تحصیل و کودکان",
        "tools": "آموزش و ابزار",
        "art": "هنر و خلاقیت",
        "writing": "نوشت‌افزار",
    }
    return render(request, 'store/product_detail.html', {
        "product": product,
        "category_title": category_names.get(category),
    })
