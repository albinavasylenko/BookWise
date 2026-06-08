from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import UserBookRating


class RegistrationForm(UserCreationForm):
    email = forms.EmailField(label="Електронна пошта", required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({"class": "form-control"})

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]
        labels = {
            "username": "Ім'я користувача",
            "password1": "Пароль",
            "password2": "Підтвердження пароля",
        }


class RatingForm(forms.ModelForm):
    rating = forms.IntegerField(
        label="Ваша оцінка",
        min_value=1,
        max_value=5,
        widget=forms.NumberInput(attrs={"class": "form-control", "min": 1, "max": 5}),
        error_messages={
            "min_value": "Оцінка має бути від 1 до 5.",
            "max_value": "Оцінка має бути від 1 до 5.",
            "required": "Вкажіть оцінку.",
        },
    )

    class Meta:
        model = UserBookRating
        fields = ["rating"]
