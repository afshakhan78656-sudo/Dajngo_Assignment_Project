from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


class SignupForm(UserCreationForm):
    """Signup form with Email and Role (Owner / Tenant)."""

    ROLE_CHOICES = [
        ('Tenant', 'Tenant (Looking for a PG)'),
        ('Owner', 'Owner (Listing a PG)'),
    ]

    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'placeholder': 'Enter your email address'})
    )
    role = forms.ChoiceField(
        choices=ROLE_CHOICES,
        required=True,
        widget=forms.Select()
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'role', 'password1', 'password2']

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip()
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email


class LoginForm(forms.Form):
    """Simple login form for username and password."""
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={'placeholder': 'Enter username'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': 'Enter password'})
    )


class ForgotPasswordForm(forms.Form):
    """Form to request an OTP on registered email."""
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'placeholder': 'Enter your registered email'})
    )


class VerifyOTPForm(forms.Form):
    """Form to verify OTP and set a new password."""
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'placeholder': 'Registered email'})
    )
    otp = forms.CharField(
        max_length=6,
        min_length=6,
        required=True,
        widget=forms.TextInput(attrs={'placeholder': '6-digit OTP'})
    )
    new_password = forms.CharField(
        min_length=6,
        required=True,
        widget=forms.PasswordInput(attrs={'placeholder': 'Enter new password'})
    )
    confirm_password = forms.CharField(
        min_length=6,
        required=True,
        widget=forms.PasswordInput(attrs={'placeholder': 'Confirm new password'})
    )

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get('new_password')
        password2 = cleaned_data.get('confirm_password')
        if password1 and password2 and password1 != password2:
            self.add_error('confirm_password', 'Passwords do not match.')
        return cleaned_data
