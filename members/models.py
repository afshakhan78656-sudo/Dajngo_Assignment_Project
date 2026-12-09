from django.contrib.auth.models import User
from django.db import models


class UserProfile(models.Model):
    """Stores user role (Owner or Tenant) and optional phone number."""
    ROLE_CHOICES = [
        ('Owner', 'Owner'),
        ('Tenant', 'Tenant'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='Tenant')
    phone = models.CharField(max_length=15, blank=True, default='')

    def __str__(self):
        return f"{self.user.username} ({self.role})"


class PasswordResetOTP(models.Model):
    """Stores 6-digit OTP codes sent by email for password reset."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='password_otps')
    otp = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False)

    def __str__(self):
        return f"OTP for {self.user.username}"
