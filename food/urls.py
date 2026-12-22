from django.urls import path

from .views import create_order, menu_view


urlpatterns = [
    path(
        "",
        menu_view,
        name="food_menu",
    ),

    path(
        "order/",
        create_order,
        name="create_food_order",
    ),
]