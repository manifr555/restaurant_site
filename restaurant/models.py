from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User

class MenuItem(models.Model):
    name = models.CharField(max_length=200)  # نام غذا
    description = models.TextField(blank=True)  # توضیحات
    price = models.DecimalField(max_digits=8, decimal_places=2)  # قیمت
    image = models.ImageField(upload_to='menu_images/', blank=True, null=True)  
    # تصویر غذا - در فولدر media/menu_images ذخیره می‌شود

    def __str__(self):
        return f"{self.name} - {self.price}"

class Table(models.Model):
    number = models.PositiveIntegerField(unique=True)  # شماره میز

    def __str__(self):
        return f"طاولة {self.number}"  # میز شماره X

class Order(models.Model):
    table = models.ForeignKey(Table, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    paid = models.BooleanField(default=False)  # پرداخت شده یا نه

    def total(self):
        return sum(item.total() for item in self.items.all())

    def __str__(self):
        return f"طلب #{self.id} - {self.table}"  # سفارش شماره X - میز Y

class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    menu_item = models.ForeignKey(MenuItem, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(default=1)  # تعداد

    def total(self):
        return self.menu_item.price * self.quantity

class PaymentPlan(models.Model):
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='plan')
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)  # مبلغ کل
    installments = models.PositiveIntegerField(default=1)  # تعداد اقساط
    created_at = models.DateTimeField(default=timezone.now)

    def installment_amount(self):
        return (self.total_amount / self.installments) if self.installments else self.total_amount

class Installment(models.Model):
    plan = models.ForeignKey(PaymentPlan, related_name='installments_list', on_delete=models.CASCADE)
    number = models.PositiveIntegerField()  # شماره قسط
    amount = models.DecimalField(max_digits=10, decimal_places=2)  # مبلغ قسط
    paid = models.BooleanField(default=False)  # آیا پرداخت شده؟
    paid_at = models.DateTimeField(null=True, blank=True)  # تاریخ پرداخت

    def __str__(self):
        return f"قسط {self.number} - {'مدفوع' if self.paid else 'معلق'}"  
        # قسط شماره X - پرداخت شده یا معلق
