from django.contrib.auth import models as base_models
from django.db import models
from django.db.models.functions import Lower
from django.utils import timezone

from apps.users import managers


class User(base_models.AbstractBaseUser, base_models.PermissionsMixin):
    email = models.EmailField(unique=True)
    first_name = models.CharField(max_length=100, null=True, blank=True)
    last_name = models.CharField(max_length=100, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    date_joined = models.DateTimeField(default=timezone.now)

    REQUIRED_FIELDS = []
    USERNAME_FIELD = "email"

    objects = managers.UserManager()

    class Meta:
        constraints = [
            models.UniqueConstraint(
                Lower("email"),
                name="users_user_email_ci_unique",
                violation_error_message="User with this Email already exists.",
            ),
            models.CheckConstraint(condition=~models.Q(email=""), name="users_user_email_not_empty"),
        ]

    def get_full_name(self):
        return " ".join(filter(None, [self.first_name, self.last_name]))

    def get_short_name(self):
        return self.first_name or ""

    def get_username(self):
        return self.email


class Group(base_models.Group):
    class Meta:
        proxy = True
