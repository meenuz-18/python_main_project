from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    user_type = models.CharField(max_length=10, default='customer')  # customer or worker
    phone = models.CharField(max_length=15, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)

    def __str__(self):
        return f"{self.user.username} - {self.user_type}"


# Service Category (Cleaning, Electrical, Plumbing, etc.)
class ServiceCategory(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    image = models.ImageField(upload_to='category_images/', blank=True, null=True)

    def __str__(self):
        return self.name


# Service (specific service under servicecategory)
class Service(models.Model):
    category = models.ForeignKey(ServiceCategory, on_delete=models.CASCADE, related_name='services')
    name = models.CharField(max_length=100)
    description = models.TextField()
    base_price = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to='service_images/', blank=True, null=True)

    def __str__(self):
        return f"{self.name} ({self.category.name})"


# Worker Service (which worker provides which service)
class WorkerService(models.Model):
    worker = models.ForeignKey(Profile, on_delete=models.CASCADE, limit_choices_to={'user_type': 'worker'})
    service_category = models.ForeignKey(ServiceCategory, on_delete=models.CASCADE, blank=True)  # Main category
    services = models.ManyToManyField(Service, blank=True)  # Specific services
    price = models.DecimalField(max_digits=10, decimal_places=2)
    experience = models.PositiveIntegerField(default=0)
    availability = models.BooleanField(default=True)

    def __str__(self):
        service_names = ", ".join(s.name for s in self.services.all())
        return f"{self.worker.user.username} - {self.service_category.name} ({service_names})"


# Booking (Customer books a service from a worker)
class Booking(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    )
    customer = models.ForeignKey(Profile, on_delete=models.CASCADE, limit_choices_to={'user_type': 'customer'})
    worker_service = models.ForeignKey(WorkerService, on_delete=models.CASCADE)
    booking_date = models.DateTimeField(default=timezone.now)
    scheduled_date = models.DateTimeField(default=timezone.now)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    address = models.TextField()
    total_price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)

    def __str__(self):
        return f"Booking by {self.customer.user.username} - {self.worker_service.service_category.name}"


# Payment
class Payment(models.Model):
    PAYMENT_STATUS = (
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('failed', 'Failed'),
    )
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_date = models.DateTimeField(default=timezone.now)
    status = models.CharField(max_length=20, choices=PAYMENT_STATUS, default='pending')

    def __str__(self):
        return f"Payment for Booking #{self.booking.id} - {self.status}"


# Review & Rating
class Review(models.Model):
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE)
    rating = models.PositiveIntegerField(default=1)  # 1-5 stars
    comment = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Review {self.rating}/5 for {self.booking.worker_service.worker.user.username}"
