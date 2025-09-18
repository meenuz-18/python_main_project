from django.contrib import admin
from .models import Profile, ServiceCategory, Service, WorkerService, Booking,Payment,Review

admin.site.register(Profile)
admin.site.register(ServiceCategory)
admin.site.register(Service)
admin.site.register(WorkerService)
admin.site.register(Booking)
admin.site.register(Payment)
admin.site.register(Review)
