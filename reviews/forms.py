from django import forms

from .models import Review


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = (
            "rating",
            "text",
        )

        widgets = {
            "rating": forms.Select(
                choices=[
                    (1, "1 — Очень плохо"),
                    (2, "2 — Плохо"),
                    (3, "3 — Нормально"),
                    (4, "4 — Хорошо"),
                    (5, "5 — Отлично"),
                ]
            ),

            "text": forms.Textarea(
                attrs={
                    "rows": 5,
                    "placeholder": "Ваш отзыв",
                }
            ),
        }

        labels = {
            "rating": "Оценка",
            "text": "Текст отзыва",
        }