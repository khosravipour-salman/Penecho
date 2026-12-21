from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from store.models import Cart, CartItem, Category, Order, OrderItem, Product


USER_NAMES = (
    ("sara", "سارا"),
    ("nima", "نیما"),
    ("maryam", "مریم"),
    ("reza", "رضا"),
    ("tina", "تینا"),
)

CATEGORY_NAMES = (
    ("پر فروش‌ترین", "bestsellers"),
    ("تحصیل و کودکان", "education"),
    ("آموزش و ابزار", "tools"),
    ("هنر و خلاقیت", "art"),
    ("نوشت‌افزار", "writing"),
)

EXISTING_PRODUCTS = (
    ("روان‌نویس ساکورا", "sakura-pen", 140000, "04.png", "writing"),
    ("قیچی ساپی", "sapi-scissors", 220000, "03.png", "tools"),
    ("چسب مایع رازی", "razi-liquid-glue", 140000, "02.png", "art"),
    ("چسب کاغذی واشی - ۱۲ عددی", "washi-tape", 125000, "01.png", "art"),
    ("آهنربا ۲۰ عددی", "magnet-20", 350000, "07.png", "education"),
    ("چراغ مطالعه باسئوس", "baseus-desk-lamp", 3180000, "08.png", "education"),
    ("منگنه دلی", "deli-stapler", 390000, "06.png", "writing"),
    ("مداد رنگی ۴۸ رنگ", "48-color-pencil", 1099000, "05.png", "art"),
)

PRODUCT_TYPES = (
    ("روان‌نویس", "Pen", 95000),
    ("مداد فشاری", "Pencil", 180000),
    ("پاک‌کن", "Eraser", 45000),
    ("خط‌کش", "Ruler", 65000),
    ("دفترچه", "Notebook", 220000),
    ("جلد دفتر", "Cover", 110000),
    ("تراش", "Sharpener", 55000),
    ("ماژیک هایلایت", "Marker", 175000),
    ("کاغذ رنگی", "Paper", 280000),
    ("قلم‌مو", "Brush", 130000),
    ("چسب", "Glue", 90000),
    ("قیچی", "Scissors", 205000),
)


class Command(BaseCommand):
    help = "ایجاد داده‌های آزمایشی کاربران، محصولات، سبدهای خرید و سفارش‌های قبلی"

    @transaction.atomic
    def handle(self, *args, **options):
        categories = {}
        for index, (name, slug) in enumerate(CATEGORY_NAMES, start=1):
            category, _ = Category.objects.update_or_create(
                slug=slug,
                defaults={
                    "name": name,
                    "order": index,
                    "is_active": True,
                },
            )
            categories[slug] = category

        products = []
        for name, slug, price, static_image, category_slug in EXISTING_PRODUCTS:
            product, _ = Product.objects.update_or_create(
                slug=slug,
                defaults={
                    "name": name,
                    "price": price,
                    "static_image": static_image,
                    "description": f"{name}؛ محصولی کاربردی و باکیفیت برای کارهای روزمره.",
                    "color": "سفید شیری",
                    "details": "با دوام و مناسب استفاده روزانه",
                    "stock": 30,
                    "is_active": True,
                },
            )
            product.categories.set((categories[category_slug],))
            products.append(product)

        category_slugs = tuple(categories)
        for number in range(1, 83):
            type_name, english_name, base_price = PRODUCT_TYPES[(number - 1) % len(PRODUCT_TYPES)]
            category_slug = category_slugs[(number - 1) % len(category_slugs)]
            color_number = ((number - 1) // len(PRODUCT_TYPES)) + 1
            name = f"{type_name} {english_name} {color_number}"
            slug = f"dummy-{english_name.lower()}-{number:02d}"
            price = base_price + ((number % 12) * 1000)
            static_image = f"{((number - 1) % 8) + 1:02d}.png"

            product, _ = Product.objects.update_or_create(
                slug=slug,
                defaults={
                    "name": name,
                    "price": price,
                    "static_image": static_image,
                    "description": f"{name}؛ محصولی مناسب برای درس، کار و فعالیت‌های خلاقانه.",
                    "color": ("قرمز", "آبی", "سبز", "زرد", "بنفش")[number % 5],
                    "details": "کیفیت خوب و مناسب هدیه",
                    "stock": 20 + (number % 40),
                    "is_active": True,
                },
            )
            product.categories.set((categories[category_slug],))
            products.append(product)

        User = get_user_model()
        dummy_users = []
        for index, (username, display_name) in enumerate(USER_NAMES, start=1):
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    "first_name": display_name,
                    "email": f"{username}@example.com",
                },
            )
            if created:
                user.set_password("Dummy1234!")
                user.save(update_fields=["password", "first_name", "email"])
            elif not user.first_name:
                user.first_name = display_name
                user.save(update_fields=["first_name"])

            cart, _ = Cart.objects.get_or_create(user=user)
            CartItem.objects.filter(cart=cart).delete()

            while user.orders.count() < 2:
                order_number = user.orders.count() + 1
                first_product = products[((index - 1) * 2 + order_number - 1) % len(products)]
                second_product = products[((index - 1) * 2 + order_number + 4) % len(products)]

                order_items = (
                    (first_product, 1),
                    (second_product, 2 if order_number == 2 else 1),
                )
                total_amount = sum(
                    product.price * quantity * 10
                    for product, quantity in order_items
                )
                order = Order.objects.create(
                    user=user,
                    total_amount=total_amount,
                    authority=f"dummy-{username}-{order_number}",
                    reference_id=f"1000{index}{order_number}",
                    status=Order.STATUS_PAID,
                )
                for product, quantity in order_items:
                    OrderItem.objects.create(
                        order=order,
                        product=product,
                        product_name=product.name,
                        unit_price=product.price * 10,
                        quantity=quantity,
                    )

            dummy_users.append(user)

        self.stdout.write(
            self.style.SUCCESS(
                f"Data seeded: {Product.objects.count()} products, "
                f"{len(dummy_users)} users, and 2 orders per user."
            )
        )
