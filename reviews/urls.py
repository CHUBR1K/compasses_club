from django.urls import path

from .views import create_review, review_list


urlpatterns = [
    path(
        "",
        review_list,
        name="review_list",
    ),

    path(
        "create/",
        create_review,
        name="create_review",
    ),
]