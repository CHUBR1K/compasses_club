from django.contrib.auth.models import User
from django.db import models


class MenuCategory(models.Model):
    name = models.CharField(
        max_length=100,
        verbose_name="Название категории",
    )

    class Meta:
        verbose_name = "Категория меню"
        verbose_name_plural = "Категории меню"

    def __str__(self):
        return self.name


class MenuItem(models.Model):
    category = models.ForeignKey(
        MenuCategory,
        on_delete=models.CASCADE,
        related_name="items",
        verbose_name="Категория",
    )

    name = models.CharField(
        max_length=150,
        verbose_name="Название",
    )

    description = models.TextField(
        blank=True,
        verbose_name="Описание",
    )

    price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        verbose_name="Цена",
    )

    is_available = models.BooleanField(
        default=True,
        verbose_name="Доступно",
    )

    class Meta:
        verbose_name = "Позиция меню"
        verbose_name_plural = "Позиции меню"

    def __str__(self):
        return self.name


class FoodOrder(models.Model):
    STATUS_CHOICES = [
        ("new", "Новый"),
        ("cooking", "Готовится"),
        ("ready", "Готов"),
        ("completed", "Выдан"),
        ("cancelled", "Отменён"),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="food_orders",
        verbose_name="Пользователь",
    )

    total_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Стоимость",
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="new",
        verbose_name="Статус",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата создания",
    )

    class Meta:
        verbose_name = "Заказ еды"
        verbose_name_plural = "Заказы еды"

    def __str__(self):
        return f"Заказ №{self.id}"


class FoodOrderItem(models.Model):
    order = models.ForeignKey(
        FoodOrder,
        on_delete=models.CASCADE,
        related_name="items",
        verbose_name="Заказ",
    )

    menu_item = models.ForeignKey(
        MenuItem,
        on_delete=models.PROTECT,
        verbose_name="Позиция меню",
    )

    quantity = models.PositiveIntegerField(
        verbose_name="Количество",
    )

    price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        verbose_name="Цена на момент заказа",
    )

    class Meta:
        verbose_name = "Позиция заказа"
        verbose_name_plural = "Позиции заказа"

    def __str__(self):
        return f"{self.menu_item.name} × {self.quantity}"