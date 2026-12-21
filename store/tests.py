from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from django.contrib.auth.models import Group
from django.contrib import admin
from django.core.management import call_command
from unittest.mock import patch, MagicMock
import json

from .views import FRAME_NAMES, random_frame_order
from .models import Cart, CartItem, Order, OrderItem, Product


class ProductsViewTests(TestCase):
    def test_product_sections_use_the_same_eight_products(self):
        response = self.client.get(reverse("products"))

        self.assertEqual(response.status_code, 200)
        sections = response.context["sections"]
        self.assertEqual(
            [section["title"] for section in sections],
            [
                "پر فروش‌ترین",
                "تحصیل و کودکان",
                "آموزش و ابزار",
                "هنر و خلاقیت",
                "نوشت‌افزار",
            ],
        )
        for section in sections:
            self.assertEqual(len(section["products"]), 8)

    def test_category_link_moves_selected_section_to_first_place(self):
        categories = {
            "writing": "نوشت‌افزار",
            "art": "هنر و خلاقیت",
            "tools": "آموزش و ابزار",
        }
        original_order = [
            "پر فروش‌ترین",
            "تحصیل و کودکان",
            "آموزش و ابزار",
            "هنر و خلاقیت",
            "نوشت‌افزار",
        ]

        for slug, title in categories.items():
            with self.subTest(slug=slug):
                response = self.client.get(reverse("category-products", args=[slug]))

                self.assertEqual(response.status_code, 200)
                sections = response.context["sections"]
                expected_order = [title] + [
                    section_title
                    for section_title in original_order
                    if section_title != title
                ]
                self.assertEqual(
                    [section["title"] for section in sections],
                    expected_order,
                )

    def test_random_frames_use_all_four_without_adjacent_duplicates(self):
        frames = random_frame_order()

        self.assertEqual(len(frames), 8)
        self.assertEqual(set(frames), set(FRAME_NAMES))
        self.assertEqual({frame: frames.count(frame) for frame in FRAME_NAMES},
                         {frame: 2 for frame in FRAME_NAMES})
        self.assertTrue(all(
            frames[index] != frames[index + 1]
            for index in range(len(frames) - 1)
        ))

    def test_product_cards_link_to_detail_page(self):
        response = self.client.get(reverse("products"))

        self.assertContains(
            response,
            reverse("category-product-detail", args=["sakura-pen", "bestsellers"]),
        )

    def test_products_page_has_all_products_button_without_pagination(self):
        response = self.client.get(reverse("products"))

        self.assertContains(response, "تمامی محصولات")
        self.assertContains(response, reverse("all-products"))
        self.assertContains(response, "<title>محصولات - پنکو</title>", html=True)
        self.assertContains(response, 'class="products-page__all"')
        self.assertNotContains(response, 'class="pagination"')

    def test_all_products_page_lists_products_with_pagination(self):
        for number in range(24):
            Product.objects.update_or_create(
                slug=f"pagination-product-{number}",
                defaults={
                    "name": f"محصول صفحه‌بندی {number}",
                    "price": 100000 + number,
                    "static_image": "01.png",
                    "stock": 10,
                    "is_active": True,
                },
            )

        response = self.client.get(reverse("all-products"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["all_products"]), 16)
        self.assertEqual(response.context["page_obj"].number, 1)
        self.assertTrue(response.context["page_obj"].has_next())
        self.assertContains(response, 'class="pagination"')

        response = self.client.get(reverse("all-products"), {"page": 2})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["page_obj"].number, 2)
        self.assertContains(response, "محصول صفحه‌بندی")

    def test_product_detail_page_renders_selected_product(self):
        response = self.client.get(reverse("product-detail", args=["deli-stapler"]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "منگنه دلی")
        self.assertContains(response, "افزودن به سبد خرید")

    def test_writing_category_is_shown_in_breadcrumb(self):
        response = self.client.get(
            reverse("category-product-detail", args=["deli-stapler", "writing"])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "نوشت‌افزار")

    def test_signup_creates_and_logs_in_user(self):
        response = self.client.post(reverse("signup"), {
            "username": "newuser",
            "password1": "StrongPass123!",
            "password2": "StrongPass123!",
        })

        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username="newuser").exists())
        self.assertIn("_auth_user_id", self.client.session)

    def test_authenticated_user_can_add_product_to_cart(self):
        product = Product.objects.filter(slug="deli-stapler").first()
        self.assertIsNotNone(product)
        user = User.objects.create_user("buyer", password="StrongPass123!")
        self.client.login(username="buyer", password="StrongPass123!")

        response = self.client.post(
            reverse("add-to-cart", args=["deli-stapler"]),
            {"quantity": 2},
        )

        self.assertRedirects(response, reverse("cart"))
        cart_item = CartItem.objects.get(cart__user=user, product=product)
        self.assertEqual(cart_item.quantity, 2)

    def test_cart_page_displays_added_product(self):
        user = User.objects.create_user("cartuser", password="StrongPass123!")
        self.client.login(username="cartuser", password="StrongPass123!")
        product = Product.objects.get(slug="deli-stapler")
        cart = Cart.objects.create(user=user)
        CartItem.objects.create(cart=cart, product=product, quantity=2)

        response = self.client.get(reverse("cart"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "منگنه دلی")

    def test_cart_persists_after_logout_and_login(self):
        user = User.objects.create_user("persistentbuyer", password="StrongPass123!")
        product = Product.objects.get(slug="deli-stapler")
        cart = Cart.objects.create(user=user)
        CartItem.objects.create(cart=cart, product=product, quantity=3)

        self.client.login(username="persistentbuyer", password="StrongPass123!")
        self.client.get(reverse("logout"))
        self.assertTrue(CartItem.objects.filter(cart__user=user).exists())

        self.client.login(username="persistentbuyer", password="StrongPass123!")
        response = self.client.get(reverse("cart"))

        self.assertContains(response, "منگنه دلی")
        self.assertContains(response, "<span>3</span>", html=True)

    def test_out_of_stock_product_displays_unavailable(self):
        product = Product.objects.get(slug="deli-stapler")
        product.stock = 0
        product.save(update_fields=["stock"])

        response = self.client.get(
            reverse("category-product-detail", args=["deli-stapler", "writing"])
        )

        self.assertContains(response, "ناموجود")

    def test_cart_continue_button_opens_products_page(self):
        response = self.client.get(reverse("cart"))

        self.assertContains(response, 'href="/products/"')

    def test_seed_dummy_data_is_idempotent_and_creates_expected_records(self):
        call_command("seed_dummy_data")
        call_command("seed_dummy_data")

        self.assertEqual(Product.objects.count(), 90)
        for username in ("sara", "nima", "maryam", "reza", "tina"):
            user = User.objects.get(username=username)
            self.assertTrue(Cart.objects.filter(user=user).exists())
            self.assertFalse(CartItem.objects.filter(cart__user=user).exists())
            self.assertEqual(user.orders.count(), 2)

    def test_admin_does_not_register_groups(self):
        self.assertNotIn(Group, admin.site._registry)

    def test_admin_registers_one_cart_per_user_with_inline_items(self):
        from .admin import CartAdmin

        cart_admin = admin.site._registry.get(Cart)
        self.assertIsInstance(cart_admin, CartAdmin)
        self.assertTrue(cart_admin.inlines)

    def test_anonymous_navbar_hides_cart(self):
        response = self.client.get(reverse("products"))

        self.assertNotContains(response, '>سبد خرید</a>')

    def test_contact_page_renders_fake_information(self):
        response = self.client.get(reverse("contact"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "hello@pengo.example")
        self.assertContains(response, "۰۲۱-۸۸۴۴-۵۶۷۸")

    def test_detail_product_image_is_constrained_inside_frame(self):
        from django.contrib.staticfiles import finders

        css_path = finders.find("store/css/product-detail.css")
        with open(css_path, "r", encoding="utf-8") as css_file:
            css = css_file.read()

        self.assertIn("width: 62%", css)
        self.assertIn("height: 62%", css)
        self.assertIn("object-fit: contain", css)

    def test_logged_in_user_can_view_order_history(self):
        user = User.objects.create_user("orderbuyer", password="StrongPass123!")
        product = Product.objects.get(slug="deli-stapler")
        order = Order.objects.create(
            user=user,
            total_amount=3900000,
            authority="A-test-authority",
            reference_id="123456",
        )
        OrderItem.objects.create(
            order=order,
            product=product,
            product_name=product.name,
            unit_price=3900000,
            quantity=1,
        )
        self.client.login(username="orderbuyer", password="StrongPass123!")

        response = self.client.get(reverse("orders"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "خریدهای من")
        self.assertContains(response, "منگنه دلی")

    def test_anonymous_user_cannot_view_order_history(self):
        response = self.client.get(reverse("orders"))

        self.assertRedirects(response, "/login/?next=/orders/")

    def test_cart_checkout_redirects_to_zarinpal_sandbox(self):
        user = User.objects.create_user("checkoutbuyer", password="StrongPass123!")
        product = Product.objects.get(slug="deli-stapler")
        cart = Cart.objects.create(user=user)
        CartItem.objects.create(cart=cart, product=product, quantity=1)
        self.client.login(username="checkoutbuyer", password="StrongPass123!")

        gateway_result = MagicMock()
        gateway_result.returncode = 0
        gateway_result.stdout = json.dumps({
            "data": {"code": 100, "authority": "A000000000000000000000000000test"},
        })
        gateway_result.stderr = ""

        with patch("subprocess.run", return_value=gateway_result):
            gateway = self.client.get(reverse("checkout"))

        self.assertRedirects(
            gateway,
            "https://sandbox.zarinpal.com/pg/StartPay/A000000000000000000000000000test",
            fetch_redirect_response=False,
        )
