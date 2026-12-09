from django.contrib.auth.models import User
from django.db import models


class Locality(models.Model):
    """Stores Ahmedabad localities where PGs and hostels are located."""
    name = models.CharField(max_length=100)
    city = models.CharField(max_length=100, default='Ahmedabad')

    class Meta:
        verbose_name_plural = 'Localities'
        ordering = ['name']

    def __str__(self):
        return f"{self.name}, {self.city}"


class PG(models.Model):
    """Stores PG accommodation details."""
    GENDER_CHOICES = [
        ('Boys', 'Boys'),
        ('Girls', 'Girls'),
        ('Any', 'Any'),
    ]

    IMAGE_CHOICES = [
        ('pg_room_1.svg', 'Modern Single Room'),
        ('pg_room_2.svg', 'Shared Student Dorm'),
        ('pg_room_3.svg', 'Cozy Hostel Suite'),
        ('pg_room_4.svg', 'Executive AC Room'),
    ]

    name = models.CharField(max_length=150)
    locality = models.ForeignKey(Locality, on_delete=models.CASCADE, related_name='pgs')
    monthly_rent = models.IntegerField()
    gender_type = models.CharField(max_length=10, choices=GENDER_CHOICES, default='Any')
    available_beds = models.IntegerField(default=1)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='owned_pgs')
    latitude = models.FloatField(blank=True, null=True)
    longitude = models.FloatField(blank=True, null=True)
    address = models.CharField(max_length=255, blank=True, default='')
    amenities = models.CharField(
        max_length=255,
        blank=True,
        default='WiFi, Meals, Housekeeping, CCTV'
    )
    description = models.TextField(blank=True, default='')
    image_choice = models.CharField(
        max_length=50,
        choices=IMAGE_CHOICES,
        blank=True,
        default='pg_room_1.svg'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-id']

    def __str__(self):
        return f"{self.name} ({self.locality.name})"


class Booking(models.Model):
    """Stores bed reservation and token payment status."""
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Paid', 'Paid'),
        ('Failed', 'Failed'),
    ]

    tenant = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    pg = models.ForeignKey(PG, on_delete=models.CASCADE, related_name='bookings')
    token_amount = models.IntegerField(default=1000)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    stripe_session_id = models.CharField(max_length=255, blank=True, null=True)
    beds_reduced = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Booking #{self.id} - {self.tenant.username} - {self.pg.name}"


class VisitRequest(models.Model):
    """Stores student requests to visit a PG property."""
    pg = models.ForeignKey(PG, on_delete=models.CASCADE, related_name='visit_requests')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    full_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    visit_date = models.DateField()
    message = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.full_name} - {self.pg.name} ({self.visit_date})"


class ContactMessage(models.Model):
    """Stores messages submitted from the Contact Us page."""
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=150)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - {self.subject}"


class NewsletterSubscriber(models.Model):
    """Stores email addresses subscribed to the StayFinder newsletter."""
    email = models.EmailField(unique=True)
    subscribed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.email
