from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
from django.shortcuts import render
from django.utils import timezone

from club.models import BalanceTransaction
from club.models import Booking

from .forms import RegisterForm


def register_view(request):
    if request.user.is_authenticated:
        return redirect("profile")

    if request.method == "POST":
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()

            BalanceTransaction.objects.create(
                user=user,
                amount=Decimal("500.00"),
                transaction_type="top_up",
                description="Стартовый баланс при регистрации",
            )

            login(request, user)

            messages.success(
                request,
                "Аккаунт создан. На баланс начислено 500 ₽.",
            )

            return redirect("profile")
    else:
        form = RegisterForm()

    return render(
        request,
        "accounts/register.html",
        {
            "form": form,
        },
    )


@login_required
def profile_view(request):
    Booking.objects.filter(
        user=request.user,
        status="active",
        end_time__lte=timezone.now(),
    ).update(
        status="completed",
    )

    bookings = Booking.objects.filter(
        user=request.user,
    ).select_related(
        "computer",
    ).order_by(
        "-created_at",
    )

    transactions = BalanceTransaction.objects.filter(
        user=request.user,
    ).order_by(
        "-created_at",
    )

    balance = BalanceTransaction.get_user_balance(
        request.user,
    )

    return render(
        request,
        "accounts/profile.html",
        {
            "bookings": bookings,
            "transactions": transactions,
            "balance": balance,
        },
    )


@login_required
def top_up_balance(request):
    if request.method != "POST":
        return redirect("profile")

    amount_text = request.POST.get(
        "amount",
        "0",
    )

    try:
        amount = Decimal(amount_text)
    except Exception:
        amount = Decimal("0")

    if amount <= 0:
        messages.error(
            request,
            "??????? ????? ?????? ????.",
        )
        return redirect("profile")

    BalanceTransaction.objects.create(
        user=request.user,
        amount=amount,
        transaction_type="top_up",
        description="?????????? ???????",
    )

    messages.success(
        request,
        f"?????? ???????? ?? {amount} ?.",
    )
    return redirect("profile")
