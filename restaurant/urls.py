from django.urls import path
from . import views

app_name = 'restaurant'

urlpatterns = [
    path("signup/", views.signup_view, name="signup"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path('', views.menu_view, name='menu'),  # صفحه منو
    path('cart/', views.cart_view, name='cart'),  # سبد خرید
    path('add-to-cart/', views.add_to_cart, name='add_to_cart'),  # افزودن به سبد
    path('checkout/', views.checkout_view, name='checkout'),  # پرداخت
    path('accountant/', views.accountant_view, name='accountant'),  # حسابدار
    path('pay-installment/<int:installment_id>/', views.pay_installment, name='pay_installment'),  
    # پرداخت قسط
]
