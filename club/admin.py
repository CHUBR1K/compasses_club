from django.contrib import admin

from .models import (
    BalanceTransaction,
    Booking,
    Computer,
    ComputerZone,
)


@admin.register(ComputerZone)
class ComputerZoneAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
    )


@admin.register(Computer)
class ComputerAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
        "zone",
        "price_per_hour",
        "status",
    )

    list_filter = (
        "zone",
        "status",
    )

    search_fields = (
        "name",
        "processor",
        "gpu",
    )


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "computer",
        "start_time",
        "end_time",
        "total_price",
        "status",
    )

    list_filter = (
        "status",
        "computer",
    )

    search_fields = (
        "user__username",
        "computer__name",
    )


@admin.register(BalanceTransaction)
class BalanceTransactionAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "amount",
        "transaction_type",
        "description",
        "created_at",
    )

    list_filter = (
        "transaction_type",
        "created_at",
    )

    search_fields = (
        "user__username",
        "description",
    )