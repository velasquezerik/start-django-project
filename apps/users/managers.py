from django.contrib.auth import models as base_models
from django.db.models import Value
from django.db.models.functions import Lower


class UserManager(base_models.BaseUserManager):
    def get_by_natural_key(self, email):
        # Ignore case, and compare with LOWER() so the unique index is used
        return self.alias(email_lower=Lower("email")).get(email_lower=Lower(Value(email)))

    def create_user(self, email, first_name=None, last_name=None, password=None, **extra_fields):
        if not email:
            raise ValueError("The Email must be set")
        email = self.normalize_email(email)
        user = self.model(email=email, first_name=first_name, last_name=last_name, **extra_fields)
        user.set_password(password)
        user.save()
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_active", True)

        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")
        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        return self.create_user(email, password=password, **extra_fields)
