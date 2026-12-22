from datetime import timedelta

from django import forms
from django.utils import timezone

from .models import Booking


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = (
            "start_time",
            "end_time",
        )

        widgets = {
            "start_time": forms.DateTimeInput(
                format="%Y-%m-%dT%H:%M",
                attrs={
                    "type": "datetime-local",
                    "class": "form-control",
                },
            ),

            "end_time": forms.DateTimeInput(
                format="%Y-%m-%dT%H:%M",
                attrs={
                    "type": "datetime-local",
                    "class": "form-control",
                },
            ),
        }

        labels = {
            "start_time": "Дата и время начала",
            "end_time": "Дата и время окончания",
        }

    def clean(self):
        cleaned_data = super().clean()

        start_time = cleaned_data.get("start_time")
        end_time = cleaned_data.get("end_time")

        if not start_time or not end_time:
            return cleaned_data

        current_timezone = timezone.get_current_timezone()

        if timezone.is_naive(start_time):
            start_time = timezone.make_aware(
                start_time,
                current_timezone,
            )

        if timezone.is_naive(end_time):
            end_time = timezone.make_aware(
                end_time,
                current_timezone,
            )

        now = timezone.localtime()

        if start_time <= now:
            self.add_error(
                "start_time",
                "Дата и время начала уже прошли.",
            )

        if end_time <= start_time:
            self.add_error(
                "end_time",
                "Окончание должно быть позже начала.",
            )

        if end_time - start_time < timedelta(hours=1):
            raise forms.ValidationError(
                "Минимальная длительность — 1 час."
            )

        cleaned_data["start_time"] = start_time
        cleaned_data["end_time"] = end_time

        return cleaned_data