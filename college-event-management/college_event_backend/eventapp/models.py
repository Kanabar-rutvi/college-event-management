from django.db import models
from django.utils import timezone
from django.contrib.auth.models import AbstractUser

# Choices for user roles
ROLE_CHOICES = (
    ('student', 'Student'),
    ('organizer', 'Organizer'),
    ('admin', 'Admin'),
)

# College model
class College(models.Model):
    name = models.CharField(max_length=255)

    def __str__(self):
        return self.name

# Custom user model
class CustomUser(AbstractUser):
    name = models.CharField(max_length=100)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student')
    phone_number = models.CharField(max_length=15, blank=True)
    college = models.ForeignKey(College, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"{self.username} ({self.role})"

# Event model
class Event(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    date = models.DateField()
    time = models.TimeField()
    venue = models.CharField(max_length=100)
    created_at = models.DateTimeField(default=timezone.now)
    college = models.ForeignKey(College, related_name='events', on_delete=models.CASCADE)
    organizer = models.ForeignKey(CustomUser, related_name='organized_events', on_delete=models.CASCADE)

    def __str__(self):
        return self.title

# Registration model
class Registration(models.Model):
    user = models.ForeignKey(CustomUser, related_name='registrations', on_delete=models.CASCADE)
    event = models.ForeignKey(Event, related_name='event_registrations', on_delete=models.CASCADE)
    registered_at = models.DateTimeField(default=timezone.now)

    class Meta:
        unique_together = ('user', 'event')

    def __str__(self):
        return f"{self.user.username} registered for {self.event.title}"
