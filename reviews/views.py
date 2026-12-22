from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import ReviewForm
from .models import Review


def review_list(request):
    reviews = Review.objects.select_related(
        "user"
    ).all()

    return render(
        request,
        "reviews/review_list.html",
        {
            "reviews": reviews,
            "form": ReviewForm(),
        },
    )


@login_required
def create_review(request):
    if request.method != "POST":
        return redirect("review_list")

    form = ReviewForm(request.POST)

    if form.is_valid():
        review = form.save(commit=False)
        review.user = request.user
        review.save()

        messages.success(
            request,
            "Ваш отзыв опубликован.",
        )
    else:
        messages.error(
            request,
            "Проверьте заполнение формы.",
        )

    return redirect("review_list")