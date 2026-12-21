from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class Category(models.Model):
    name = models.CharField("نام دسته‌بندی", max_length=100, unique=True)
    slug = models.SlugField("شناسه", max_length=100, unique=True, allow_unicode=True, blank=True)
    order = models.PositiveIntegerField("ترتیب نمایش", default=0)
    is_active = models.BooleanField("فعال", default=True)

    class Meta:
        ordering = ("order", "name")
        verbose_name = "دسته‌بندی"
        verbose_name_plural = "دسته‌بندی‌ها"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name, allow_unicode=True)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Product(models.Model):
    name = models.CharField("نام محصول", max_length=150)
    slug = models.SlugField("شناسه", max_length=150, unique=True, allow_unicode=True, blank=True)
    price = models.PositiveIntegerField("قیمت (تومان)")
    description = models.TextField("توضیحات", blank=True)
    categories = models.ManyToManyField(Category, verbose_name="دسته‌بندی‌ها", related_name="products")
    image = models.ImageField("تصویر محصول", upload_to="products/", blank=True)
    static_image = models.CharField("تصویر موجود در قالب سایت", max_length=100, blank=True)
    color = models.CharField("رنگ", max_length=100, default="سفید شیری", blank=True)
    details = models.CharField("توضیحات ویژگی", max_length=200, default="با دوام", blank=True)
    stock = models.PositiveIntegerField("تعداد موجودی", default=0)
    is_active = models.BooleanField("فعال", default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("name",)
        verbose_name = "محصول"
        verbose_name_plural = "محصولات"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name, allow_unicode=True)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("product-detail", args=[self.slug])

    def __str__(self):
        return self.name


class Cart(models.Model):
    user = models.OneToOneField(
        "auth.User",
        on_delete=models.CASCADE,
        related_name="cart",
        verbose_name="کاربر",
    )
    created_at = models.DateTimeField("تاریخ ایجاد", auto_now_add=True)
    updated_at = models.DateTimeField("آخرین به‌روزرسانی", auto_now=True)

    class Meta:
        verbose_name = "سبد خرید"
        verbose_name_plural = "سبدهای خرید"

    def __str__(self):
        return f"سبد خرید {self.user.username}"


class CartItem(models.Model):
    cart = models.ForeignKey(
        Cart,
        on_delete=models.CASCADE,
        related_name="items",
        verbose_name="سبد خرید",
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="cart_items",
        verbose_name="محصول",
    )
    quantity = models.PositiveIntegerField("تعداد", default=1)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("cart", "product")
        verbose_name = "محصول سبد خرید"
        verbose_name_plural = "محصولات سبد خرید"

    def __str__(self):
        return f"{self.cart.user.username} - {self.product.name}"


class Order(models.Model):
    STATUS_PAID = "paid"
    STATUS_CHOICES = (
        (STATUS_PAID, "پرداخت موفق"),
    )

    user = models.ForeignKey(
        "auth.User",
        on_delete=models.CASCADE,
        related_name="orders",
        verbose_name="کاربر",
    )
    total_amount = models.PositiveIntegerField("مبلغ کل (ریال)")
    authority = models.CharField("شناسه زرین‌پال", max_length=100)
    reference_id = models.CharField("شماره پیگیری", max_length=100, blank=True)
    status = models.CharField("وضعیت", max_length=20, choices=STATUS_CHOICES, default=STATUS_PAID)
    created_at = models.DateTimeField("زمان خرید", auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)
        verbose_name = "خرید"
        verbose_name_plural = "خریدها"

    def __str__(self):
        return f"خرید {self.id} - {self.user.username}"


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items",
        verbose_name="خرید",
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name="order_items",
        verbose_name="محصول",
    )
    product_name = models.CharField("نام محصول هنگام خرید", max_length=150)
    unit_price = models.PositiveIntegerField("قیمت واحد (ریال)")
    quantity = models.PositiveIntegerField("تعداد")

    class Meta:
        verbose_name = "محصول خریداری‌شده"
        verbose_name_plural = "محصولات خریداری‌شده"

    @property
    def subtotal(self):
        return self.unit_price * self.quantity

    def __str__(self):
        return f"{self.product_name} × {self.quantity}"
