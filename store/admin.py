from django.contrib import admin
from django.contrib.auth.models import Group
from django.utils.html import format_html

from .models import Cart, CartItem, Category, Order, OrderItem, Product

admin.site.unregister(Group)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "order", "is_active")
    list_editable = ("order", "is_active")
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}
    ordering = ("order", "name")


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "price", "stock", "is_active", "category_names", "image_preview")
    list_filter = ("is_active", "categories")
    search_fields = ("name", "description")
    filter_horizontal = ("categories",)
    prepopulated_fields = {"slug": ("name",)}
    list_editable = ("price", "stock", "is_active")
    fields = (
        "name", "slug", "price", "description", "categories",
        "image", "static_image", "color", "details", "stock", "is_active",
    )

    def category_names(self, obj):
        return "، ".join(category.name for category in obj.categories.all())
    category_names.short_description = "دسته‌بندی‌ها"

    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="width:50px;height:50px;object-fit:contain;">', obj.image.url)
        if obj.static_image:
            return format_html('<img src="/static/store/images/products/{}" style="width:50px;height:50px;object-fit:contain;">', obj.static_image)
        return "-"
    image_preview.short_description = "تصویر"


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0
    fields = ("product", "quantity")
    autocomplete_fields = ("product",)


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ("user", "item_count", "updated_at")
    search_fields = ("user__username", "user__email")
    readonly_fields = ("created_at", "updated_at")
    inlines = (CartItemInline,)

    def item_count(self, obj):
        return obj.items.count()
    item_count.short_description = "تعداد محصولات"


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    can_delete = False
    fields = ("product_name", "unit_price", "quantity", "subtotal")
    readonly_fields = ("product_name", "unit_price", "quantity", "subtotal")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "total_amount", "status", "authority", "reference_id", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("id", "user__username", "authority", "reference_id")
    readonly_fields = ("user", "total_amount", "authority", "reference_id", "status", "created_at")
    inlines = (OrderItemInline,)
