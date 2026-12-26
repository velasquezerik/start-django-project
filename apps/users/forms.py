from django import forms
from django.utils.translation import gettext_lazy as _

from . import models


class ProfileForm(forms.ModelForm):
    """What users may change about themselves. The email has its own page, so that it is verified."""

    class Meta:
        model = models.User
        fields = ["first_name", "last_name"]
        labels = {"first_name": _("First name"), "last_name": _("Last name")}
        widgets = {
            "first_name": forms.TextInput(attrs={"autocomplete": "given-name"}),
            "last_name": forms.TextInput(attrs={"autocomplete": "family-name"}),
        }
