from django.contrib import admin
from .models import MenuItem, Table, Order, OrderItem, PaymentPlan, Installment

# ثبت مدل‌ها در پنل ادمین
admin.site.register(MenuItem)
admin.site.register(Table)
admin.site.register(Order)
admin.site.register(OrderItem)
admin.site.register(PaymentPlan)
admin.site.register(Installment)