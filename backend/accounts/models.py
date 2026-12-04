from django.db import models
from django.contrib.auth.models import AbstractUser
from django.contrib.auth.base_user import BaseUserManager


class CustomUserManager(BaseUserManager):
    # Custom manager for email-based authentication (no username field)

    def create_user(self, email, password=None, **extra_fields):
        # Create and save a regular user with the given email and password
        if not email:
            raise ValueError("Email address is required")

        # Normalize the domain part of the email (lowercase)
        email = self.normalize_email(email)

        user = self.model(
            email=email,
            **extra_fields
        )

        # Hash the raw password before saving
        user.set_password(password)
        user.save(using=self._db)

        return user

    def create_superuser(self, email, password=None, **extra_fields):
        # Create and save a superuser with admin privileges and ADMIN role

        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('role', 'ADMIN')

        if extra_fields.get('is_staff') is not True:
            raise ValueError("Superuser must have is_staff=True")

        if extra_fields.get('is_superuser') is not True:
            raise ValueError("Superuser must have is_superuser=True")

        return self.create_user(email, password, **extra_fields)


# Extend AbstractUser to reuse Django's built-in auth, permissions, and session support
class User(AbstractUser):

    class Role(models.TextChoices):
        CUSTOMER = 'CUSTOMER', 'Customer'
        TURF_OWNER = 'TURF_OWNER', 'Turf Owner'
        ADMIN = 'ADMIN', 'Administrator'

    # Disable the default username field since email is used as the login identifier
    username = None

    email = models.EmailField(unique=True) # Unique email for identification

    phone_number = models.CharField(
        max_length=20,
        blank=True # phone number is optional
    )

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.CUSTOMER
    )

    # Use email instead of username for authentication; no extra fields required for createsuperuser
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    objects = CustomUserManager()

    def __str__(self):
        return self.email