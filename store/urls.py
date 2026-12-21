from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('contact/', views.contact, name='contact'),
    path('signup/', views.signup, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('cart/', views.cart, name='cart'),
    path('cart/add/<str:slug>/', views.add_to_cart, name='add-to-cart'),
    path('cart/update/<str:slug>/', views.update_cart, name='update-cart'),
    path('cart/remove/<str:slug>/', views.remove_from_cart, name='remove-from-cart'),
    path('orders/', views.orders, name='orders'),
    path('checkout/', views.checkout, name='checkout'),
    path('checkout/callback/', views.checkout_callback, name='checkout-callback'),
    path('products/', views.products, name='products'),
    path('products/all/', views.all_products, name='all-products'),
    path('products/<str:category>/', views.products, name='category-products'),
    path('product/<str:slug>/', views.product_detail, name='product-detail'),
    path('product/<str:slug>/<str:category>/', views.product_detail, name='category-product-detail'),
]
