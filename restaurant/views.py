from django.shortcuts import render, redirect, get_object_or_404
from .models import MenuItem, Order, OrderItem, Table, PaymentPlan, Installment
from .forms import AddToCartForm, CheckoutForm, SignUpForm
from django.contrib.auth import login, logout
from django.utils import timezone
from decimal import Decimal
from django.contrib.auth.forms import AuthenticationForm

# ثبت‌نام
def signup_view(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # لاگین خودکار بعد از ثبت‌نام
            return redirect("/")
    else:
        form = SignUpForm()
    return render(request, "restaurant/signup.html", {"form": form})

# ورود
def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect("/")
    else:
        form = AuthenticationForm()
    return render(request, "restaurant/login.html", {"form": form})

# خروج
def logout_view(request):
    logout(request)
    return redirect("/")


CART_SESSION_KEY = 'cart_order_id'

 
def get_or_create_order(request):
    order_id = request.session.get(CART_SESSION_KEY)
    if order_id:
        try:
            return Order.objects.get(id=order_id, paid=False)
        except Order.DoesNotExist:
            pass
    order = Order.objects.create()
    request.session[CART_SESSION_KEY] = order.id
    return order

def menu_view(request):
    items = MenuItem.objects.all()
    form = AddToCartForm()
    return render(request, 'restaurant/menu.html', {'items': items, 'form': form})

 
def add_to_cart(request):
    if request.method == 'POST':
        form = AddToCartForm(request.POST)
        if form.is_valid():
            item = get_object_or_404(MenuItem, id=form.cleaned_data['item_id'])
            qty = form.cleaned_data['quantity']
            order = get_or_create_order(request)
            oi, created = OrderItem.objects.get_or_create(order=order, menu_item=item, defaults={'quantity': qty})
            if not created:
                oi.quantity += qty
                oi.save()
    return redirect('restaurant:menu')

 
def cart_view(request):
    order = get_or_create_order(request)
    return render(request, 'restaurant/cart.html', {'order': order})

 
def checkout_view(request):
    order = get_or_create_order(request)
    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            table_number = form.cleaned_data.get('table_number')
            installments = form.cleaned_data.get('installments') or 1
            if table_number:
                table, _ = Table.objects.get_or_create(number=table_number)
                order.table = table
                order.save()

            total = Decimal(order.total())
            plan = PaymentPlan.objects.create(order=order, total_amount=total, installments=installments)
            per = (total / installments).quantize(Decimal('0.01'))
            for i in range(1, installments + 1):
                Installment.objects.create(plan=plan, number=i, amount=per)

            if installments == 1:
                first = plan.installments_list.first()
                first.paid = True
                first.paid_at = timezone.now()
                first.save()
                order.paid = True
                order.save()

            try:
                del request.session[CART_SESSION_KEY]
            except KeyError:
                pass
            return redirect('restaurant:accountant')
    else:
        form = CheckoutForm()
    return render(request, 'restaurant/checkout.html', {'order': order, 'form': form})

 
def accountant_view(request):
    tables = Table.objects.all().order_by('number')
    return render(request, 'restaurant/accountant.html', {'tables': tables})

 
def pay_installment(request, installment_id):
    inst = get_object_or_404(Installment, id=installment_id)
    inst.paid = True
    inst.paid_at = timezone.now()
    inst.save()
    plan = inst.plan
    if all(i.paid for i in plan.installments_list.all()):
        plan.order.paid = True
        plan.order.save()
    return redirect('restaurant:accountant')
