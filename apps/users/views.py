from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.views.generic import UpdateView

from . import forms, models


class ProfileView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    """The signed-in user's own profile. The URL takes no id, so nobody can open another one."""

    form_class = forms.ProfileForm
    template_name = "users/profile.html"
    success_url = reverse_lazy("profile")
    success_message = _("Your profile has been updated.")

    def get_object(self, queryset=None):
        # A copy: a rejected form would otherwise change the name shown in the menus
        return models.User.objects.get(pk=self.request.user.pk)
