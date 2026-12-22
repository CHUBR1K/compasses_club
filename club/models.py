from decimal import Decimal

from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from django.db import models


class ComputerZone(models.Model):
    name = models.CharField(
        max_length=100,
        verbose_name="Название зоны",
    )

    description = models.TextField(
        blank=True,
        verbose_name="Описание",
    )

    class Meta:
        verbose_name = "Зона"
        verbose_name_plural = "Зоны"

    def __str__(self):
        return self.name


class Computer(models.Model):
    STATUS_CHOICES = [
        ("available", "Доступен"),
        ("maintenance", "На обслуживании"),
        ("disabled", "Недоступен"),
    ]

    name = models.CharField(
        max_length=100,
        verbose_name="Название ПК",
    )

    zone = models.ForeignKey(
        ComputerZone,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="computers",
        verbose_name="Зона",
    )

    processor = models.CharField(
        max_length=200,
        verbose_name="Процессор",
    )

    gpu = models.CharField(
        max_length=200,
        verbose_name="Видеокарта",
    )

    ram = models.CharField(
        max_length=100,
        verbose_name="Оперативная память",
    )

    monitor = models.CharField(
        max_length=200,
        verbose_name="Монитор",
    )

    price_per_hour = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        validators=[
            MinValueValidator(Decimal("1.00")),
        ],
        verbose_name="Цена за час",
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="available",
        verbose_name="Статус",
    )

    class Meta:
        verbose_name = "Компьютер"
        verbose_name_plural = "Компьютеры"

    def __str__(self):
        return self.name


class Booking(models.Model):
    STATUS_CHOICES = [
        ("active", "Активна"),
        ("cancelled", "Отменена"),
        ("completed", "Завершена"),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="bookings",
        verbose_name="Пользователь",
    )

    computer = models.ForeignKey(
        Computer,
        on_delete=models.CASCADE,
        related_name="bookings",
        verbose_name="Компьютер",
    )

    start_time = models.DateTimeField(
        verbose_name="Начало бронирования",
    )

    end_time = models.DateTimeField(
        verbose_name="Окончание бронирования",
    )

    total_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Итоговая стоимость",
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="active",
        verbose_name="Статус",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата создания",
    )

    class Meta:
        verbose_name = "Бронирование"
        verbose_name_plural = "Бронирования"
        ordering = ["-created_at"]

    def __str__(self):
        return (
            f"{self.user.username} — "
            f"{self.computer.name}"
        )


class BalanceTransaction(models.Model):
    TYPES = [
        ("top_up", "Пополнение"),
        ("booking_payment", "Оплата бронирования"),
        ("booking_refund", "Возврат за бронирование"),
        ("food_payment", "Оплата еды"),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="balance_transactions",
        verbose_name="Пользователь",
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Сумма",
    )

    transaction_type = models.CharField(
        max_length=30,
        choices=TYPES,
        verbose_name="Тип операции",
    )

    description = models.CharField(
        max_length=255,
        verbose_name="Описание",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата операции",
    )

    class Meta:
        verbose_name = "Операция баланса"
        verbose_name_plural = "Операции баланса"
        ordering = ["-created_at"]

    def __str__(self):
        return (
            f"{self.user.username}: "
            f"{self.amount} ₽"
        )

    @staticmethod
    def get_user_balance(user):
        transactions = BalanceTransaction.objects.filter(
            user=user
        )

        return sum(
            (
                transaction.amount
                for transaction in transactions
            ),
            Decimal("0.00"),
        )