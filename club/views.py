from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.shortcuts import redirect
from django.shortcuts import render
from django.utils import timezone

from .forms import BookingForm
from .models import BalanceTransaction
from .models import Booking
from .models import Computer


def finish_expired_bookings():
    Booking.objects.filter(
        status="active",
        end_time__lte=timezone.now(),
    ).update(
        status="completed",
    )


def computer_list(request):
    finish_expired_bookings()

    computers = Computer.objects.all()

    return render(
        request,
        "club/computer_list.html",
        {
            "computers": computers,
        },
    )


def computer_detail(request, computer_id):
    finish_expired_bookings()

    computer = get_object_or_404(
        Computer,
        id=computer_id,
    )

    form = BookingForm()

    return render(
        request,
        "club/computer_detail.html",
        {
            "computer": computer,
            "form": form,
        },
    )


@login_required
def create_booking(request, computer_id):
    finish_expired_bookings()

    computer = get_object_or_404(
        Computer,
        id=computer_id,
    )

    if request.method != "POST":
        return redirect(
            "computer_detail",
            computer_id=computer.id,
        )

    if computer.status != "available":
        messages.error(
            request,
            "Этот компьютер сейчас недоступен.",
        )

        return redirect(
            "computer_detail",
            computer_id=computer.id,
        )

    form = BookingForm(request.POST)

    if not form.is_valid():
        return render(
            request,
            "club/computer_detail.html",
            {
                "computer": computer,
                "form": form,
            },
        )

    start_time = form.cleaned_data["start_time"]
    end_time = form.cleaned_data["end_time"]

    booking_exists = Booking.objects.filter(
        computer=computer,
        status="active",
    ).filter(
        Q(start_time__lt=end_time)
        & Q(end_time__gt=start_time)
    ).exists()

    if booking_exists:
        messages.error(
            request,
            "Компьютер уже забронирован на это время.",
        )

        return redirect(
            "computer_detail",
            computer_id=computer.id,
        )

    seconds = (
        end_time - start_time
    ).total_seconds()

    hours = Decimal(str(seconds / 3600))

    total_price = (
        hours * computer.price_per_hour
    ).quantize(Decimal("0.01"))

    balance = BalanceTransaction.get_user_balance(
        request.user
    )

    if balance < total_price:
        messages.error(
            request,
            f"Недостаточно средств. Нужно {total_price} ₽.",
        )

        return redirect("profile")

    with transaction.atomic():
        Booking.objects.create(
            user=request.user,
            computer=computer,
            start_time=start_time,
            end_time=end_time,
            total_price=total_price,
            status="active",
        )

        BalanceTransaction.objects.create(
            user=request.user,
            amount=-total_price,
            transaction_type="booking_payment",
            description=(
                f"Оплата бронирования "
                f"{computer.name}"
            ),
        )

    messages.success(
        request,
        "Компьютер успешно забронирован.",
    )

    return redirect("profile")


@login_required
def cancel_booking(request, booking_id):
    booking = get_object_or_404(
        Booking,
        id=booking_id,
        user=request.user,
    )

    if request.method != "POST":
        return redirect("profile")

    if booking.status != "active":
        messages.error(
            request,
            "Эту бронь нельзя отменить.",
        )

        return redirect("profile")

    with transaction.atomic():
        booking.status = "cancelled"
        booking.save(
            update_fields=["status"]
        )

        BalanceTransaction.objects.create(
            user=request.user,
            amount=booking.total_price,
            transaction_type="booking_refund",
            description=(
                f"Возврат за отмену "
                f"{booking.computer.name}"
            ),
        )

    messages.success(
        request,
        "Бронь отменена. Деньги возвращены.",
    )

    return redirect("profile")