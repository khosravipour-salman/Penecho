from django.db import migrations


def seed_catalog(apps, schema_editor):
    Category = apps.get_model("store", "Category")
    Product = apps.get_model("store", "Product")

    categories = [
        ("پر فروش‌ترین", "bestsellers", 1),
        ("تحصیل و کودکان", "education", 2),
        ("آموزش و ابزار", "tools", 3),
        ("هنر و خلاقیت", "art", 4),
        ("نوشت‌افزار", "writing", 5),
    ]
    category_objects = {}
    for name, slug, order in categories:
        category_objects[slug], _ = Category.objects.get_or_create(
            slug=slug,
            defaults={"name": name, "order": order, "is_active": True},
        )

    products = [
        ("روان‌نویس ساکورا", "sakura-pen", 140000, "04.png", "روان‌نویس روان و باکیفیت برای نوشتن، طراحی و ثبت یادداشت‌های روزانه."),
        ("قیچی ساپی", "sapi-scissors", 220000, "03.png", "قیچی محکم و دقیق با تیغه مقاوم، مناسب کارهای کاغذی و مدرسه."),
        ("چسب مایع رازی", "razi-liquid-glue", 140000, "02.png", "چسب مایع شفاف و کاربردی برای کارهای هنری، تحصیل و محل کار."),
        ("چسب کاغذی واشی - ۱۲ عددی", "washi-tape", 125000, "01.png", "مجموعه چسب‌های تزئینی رنگی برای دفتر، جعبه هدیه و پروژه‌های خلاقانه."),
        ("آهنربا ۲۰ عددی", "magnet-20", 350000, "07.png", "مجموعه آهنرباهای کاربردی برای تخته، دفتر و انجام فعالیت‌های آموزشی."),
        ("چراغ مطالعه باسئوس", "baseus-desk-lamp", 3180000, "08.png", "چراغ مطالعه کم‌مصرف و خوش‌ساخت برای فضای درس، مطالعه و محل کار."),
        ("منگنه دلی", "deli-stapler", 390000, "06.png", "یک منگنه باکیفیت و سبک، مناسب برای منزل، مدرسه و محل کار. با دوام و طراحی ظریف."),
        ("مداد رنگی ۴۸ رنگ", "48-color-pencil", 1099000, "05.png", "جعبه مداد رنگی متنوع برای نقاشی، طراحی و فعالیت‌های هنری کودکان."),
    ]
    for name, slug, price, static_image, description in products:
        product, _ = Product.objects.get_or_create(
            slug=slug,
            defaults={
                "name": name,
                "price": price,
                "static_image": static_image,
                "description": description,
                "stock": 20,
                "is_active": True,
            },
        )
        product.categories.set(category_objects.values())


def remove_seed(apps, schema_editor):
    Product = apps.get_model("store", "Product")
    Category = apps.get_model("store", "Category")
    Product.objects.all().delete()
    Category.objects.all().delete()


class Migration(migrations.Migration):
    dependencies = [
        ("store", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_catalog, remove_seed),
    ]
