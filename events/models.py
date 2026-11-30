from django.contrib.auth.models import User
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver


class Workshop(models.Model):
    """Represents a scheduled department workshop, colloquium, or seminar."""

    title = models.CharField(max_length=200)
    speaker_name = models.CharField(max_length=150)
    speaker_email = models.EmailField()
    session_date = models.DateField()
    venue = models.CharField(max_length=200)
    seat_limit = models.PositiveIntegerField()
    description = models.TextField()
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='workshops',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['session_date', '-created_at']

    def __str__(self):
        return f"{self.title} ({self.session_date})"


class WorkshopProposal(models.Model):
    """Represents a participant-submitted workshop proposal awaiting review."""

    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
    ]

    title = models.CharField(max_length=200)
    speaker_name = models.CharField(max_length=150)
    speaker_email = models.EmailField()
    session_date = models.DateField()
    venue = models.CharField(max_length=200)
    seat_limit = models.PositiveIntegerField()
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    submitted_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='proposals',
    )
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-submitted_at']

    def __str__(self):
        return f"Proposal: {self.title} - {self.speaker_name}"


class UserProfile(models.Model):
    """Extends Django's built-in User with a validated profile photo."""

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    profile_photo = models.ImageField(upload_to='profile_photos/', blank=True, null=True)
    department = models.CharField(max_length=120, default='Postgraduate Computer Science', blank=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"


@receiver(post_save, sender=User)
def ensure_user_profile(sender, instance, **kwargs):
    """Ensure every User always has an associated UserProfile record."""
    UserProfile.objects.get_or_create(user=instance)
