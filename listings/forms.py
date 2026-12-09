import datetime
from django import forms
from .models import ContactMessage, Locality, PG, VisitRequest


class LocalityForm(forms.ModelForm):
    """Form to add or edit a locality."""

    class Meta:
        model = Locality
        fields = ['name', 'city']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'e.g., Satellite'}),
            'city': forms.TextInput(attrs={'placeholder': 'e.g., Ahmedabad'}),
        }

    def clean_name(self):
        name = self.cleaned_data.get('name', '').strip()
        if not name:
            raise forms.ValidationError('Locality name is required.')
        return name


class PGForm(forms.ModelForm):
    """Form to add or edit a PG accommodation."""

    class Meta:
        model = PG
        fields = [
            'name',
            'locality',
            'monthly_rent',
            'gender_type',
            'available_beds',
            'latitude',
            'longitude',
            'address',
            'amenities',
            'description',
            'image_choice',
        ]
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'e.g., Sunrise Boys PG'}),
            'monthly_rent': forms.NumberInput(attrs={'placeholder': 'Between 1500 and 40000'}),
            'available_beds': forms.NumberInput(attrs={'placeholder': 'e.g., 5', 'min': '1'}),
            'latitude': forms.NumberInput(attrs={'step': 'any', 'placeholder': 'e.g., 23.0258'}),
            'longitude': forms.NumberInput(attrs={'step': 'any', 'placeholder': 'e.g., 72.5074'}),
            'address': forms.TextInput(attrs={'placeholder': 'Street / Landmark in Ahmedabad'}),
            'amenities': forms.TextInput(attrs={'placeholder': 'WiFi, Meals, AC, Laundry'}),
            'description': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Describe the rooms, rules, and nearby colleges...'}),
        }

    def clean_monthly_rent(self):
        rent = self.cleaned_data.get('monthly_rent')
        if rent is None or rent < 1500 or rent > 40000:
            raise forms.ValidationError('Monthly rent must be between ₹1,500 and ₹40,000.')
        return rent

    def clean_available_beds(self):
        beds = self.cleaned_data.get('available_beds')
        if beds is None or beds <= 0:
            raise forms.ValidationError('Available beds must be a valid positive number (at least 1).')
        return beds


class VisitRequestForm(forms.ModelForm):
    """Form for students to schedule a PG visit."""

    class Meta:
        model = VisitRequest
        fields = ['full_name', 'phone', 'visit_date', 'message']
        widgets = {
            'full_name': forms.TextInput(attrs={'placeholder': 'Your full name'}),
            'phone': forms.TextInput(attrs={'placeholder': '10-digit mobile number'}),
            'visit_date': forms.DateInput(attrs={'type': 'date'}),
            'message': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Preferred time or any questions (optional)'}),
        }

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '').strip()
        if len(phone) != 10 or not phone.isdigit():
            raise forms.ValidationError('Phone number must contain exactly 10 digits.')
        if phone[0] not in ['6', '7', '8', '9']:
            raise forms.ValidationError('Phone number must start with 6, 7, 8, or 9.')
        return phone

    def clean_visit_date(self):
        visit_date = self.cleaned_data.get('visit_date')
        if visit_date is None:
            raise forms.ValidationError('Please select a visit date.')
        if visit_date < datetime.date.today():
            raise forms.ValidationError('Visit date cannot be in the past.')
        return visit_date


class ContactForm(forms.ModelForm):
    """Form for the Contact Us page."""

    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'subject', 'message']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'Your Name'}),
            'email': forms.EmailInput(attrs={'placeholder': 'you@example.com'}),
            'subject': forms.TextInput(attrs={'placeholder': 'How can we help?'}),
            'message': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Write your message here...'}),
        }
