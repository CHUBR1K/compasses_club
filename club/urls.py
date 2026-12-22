from django.urls import path

from .views import computer_detail
from .views import computer_list
from .views import create_booking
from .views import cancel_booking


urlpatterns = [
    path(
        "",
        computer_list,
        name="computer_list",
    ),

    path(
        "<int:computer_id>/",
        computer_detail,
        name="computer_detail",
    ),

    path(
        "<int:computer_id>/book/",
        create_booking,
        name="create_booking",
    ),

    path(
        "booking/<int:booking_id>/cancel/",
        cancel_booking,
        name="cancel_booking",
    ),
]