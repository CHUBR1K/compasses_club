from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import redirect, render

from club.models import BalanceTransaction

from .models import (
    FoodOrder,
    FoodOrderItem,
    MenuCategory,
    MenuItem,
)


def menu_view(request):
    categories = MenuCategory.objects.prefetch_related(
        "items"
    )

    return render(
        request,
        "food/menu.html",
        {
            "categories": categories,
        },
    )


@login_required
def create_order(request):
    if request.method != "POST":
        return redirect("food_menu")

    menu_items = MenuItem.objects.filter(
        is_available=True
    )

    selected_items = []
    total_price = Decimal("0.00")

    for item in menu_items:
        quantity_text = request.POST.get(
            f"quantity_{item.id}",
            "0",
        )

        try:
            quantity = int(quantity_text)
        except ValueError:
            quantity = 0

        if quantity > 0:
            selected_items.append(
                {
                    "item": item,
                    "quantity": quantity,
                }
            )

            total_price += item.price * quantity

    if not selected_items:
        messages.error(
            request,
            "Выберите хотя бы один товар.",
        )
        return redirect("food_menu")

    balance = BalanceTransaction.get_user_balance(
        request.user
    )

    if balance < total_price:
        messages.error(
            request,
            (
                f"Недостаточно средств. "
                f"Стоимость заказа: {total_price} ₽."
            ),
        )
        return redirect("profile")

    with transaction.atomic():
        order = FoodOrder.objects.create(
            user=request.user,
            total_price=total_price,
            status="new",
        )

        for selected in selected_items:
            item = selected["item"]
            quantity = selected["quantity"]

            FoodOrderItem.objects.create(
                order=order,
                menu_item=item,
                quantity=quantity,
                price=item.price,
            )

        BalanceTransaction.objects.create(
            user=request.user,
            amount=-total_price,
            transaction_type="food_payment",
            description=f"Оплата заказа еды №{order.id}",
        )

    messages.success(
        request,
        (
            f"Заказ №{order.id} создан. "
            f"Списано {total_price} ₽."
        ),
    )

    return redirect("profile")