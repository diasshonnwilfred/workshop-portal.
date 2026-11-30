import os
from datetime import date

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from PIL import Image, UnidentifiedImageError

from .models import UserProfile, Workshop, WorkshopProposal


class WorkshopValidationMixin:
    """Shared server-side validation rules for Workshop and WorkshopProposal forms."""

    def clean_title(self):
        title = (self.cleaned_data.get('title') or '').strip()
        if len(title) < 3:
            raise ValidationError("Workshop title must be at least 3 characters long.")
        return title

    def clean_speaker_name(self):
        speaker = (self.cleaned_data.get('speaker_name') or '').strip()
        if len(speaker) < 2:
            raise ValidationError("Speaker name must be at least 2 characters long.")
        return speaker

    def clean_session_date(self):
        session_date = self.cleaned_data.get('session_date')
        if session_date and session_date < date.today():
            raise ValidationError("Session date cannot be in the past.")
        return session_date

    def clean_venue(self):
        venue = (self.cleaned_data.get('venue') or '').strip()
        if not venue:
            raise ValidationError("Venue is required.")
        return venue

    def clean_seat_limit(self):
        seat_limit = self.cleaned_data.get('seat_limit')
        if seat_limit is None or seat_limit <= 0:
            raise ValidationError("Seat capacity must be a positive number greater than 0.")
        return seat_limit

    def clean_description(self):
        description = (self.cleaned_data.get('description') or '').strip()
        if len(description) < 15:
            raise ValidationError("Description must be at least 15 characters long.")
        return description


class WorkshopForm(WorkshopValidationMixin, forms.ModelForm):
    """Form for creating and updating Workshop records."""

    class Meta:
        model = Workshop
        fields = [
            'title',
            'speaker_name',
            'speaker_email',
            'session_date',
            'venue',
            'seat_limit',
            'description',
        ]
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'e.g., Distributed Systems & Consensus'}),
            'speaker_name': forms.TextInput(attrs={'placeholder': 'e.g., Dr. Ananya Rao'}),
            'speaker_email': forms.EmailInput(attrs={'placeholder': 'speaker@university.edu'}),
            'session_date': forms.DateInput(attrs={'type': 'date'}),
            'venue': forms.TextInput(attrs={'placeholder': 'e.g., CS Seminar Hall 201'}),
            'seat_limit': forms.NumberInput(attrs={'min': '1', 'placeholder': 'e.g., 45'}),
            'description': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Outline topics, prerequisites, and outcomes...'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        title = cleaned_data.get('title')
        session_date = cleaned_data.get('session_date')
        if title and session_date:
            qs = Workshop.objects.filter(title__iexact=title, session_date=session_date)
            if self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise ValidationError("A workshop with this title is already scheduled on that date.")
        return cleaned_data


class WorkshopProposalForm(WorkshopValidationMixin, forms.ModelForm):
    """Form for submitting validated workshop proposals."""

    class Meta:
        model = WorkshopProposal
        fields = [
            'title',
            'speaker_name',
            'speaker_email',
            'session_date',
            'venue',
            'seat_limit',
            'description',
        ]
        labels = {
            'session_date': 'Proposed Session Date',
            'venue': 'Preferred Venue',
            'seat_limit': 'Expected Seat Capacity',
        }
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'e.g., Hands-On Rust for Systems'}),
            'speaker_name': forms.TextInput(attrs={'placeholder': 'e.g., Dr. Kavita Sharma'}),
            'speaker_email': forms.EmailInput(attrs={'placeholder': 'speaker@university.edu'}),
            'session_date': forms.DateInput(attrs={'type': 'date'}),
            'venue': forms.TextInput(attrs={'placeholder': 'e.g., CS Seminar Hall 101'}),
            'seat_limit': forms.NumberInput(attrs={'min': '1', 'placeholder': 'e.g., 40'}),
            'description': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Describe topics, prerequisites, and target audience...'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        title = cleaned_data.get('title')
        session_date = cleaned_data.get('session_date')
        if title and session_date:
            if WorkshopProposal.objects.filter(title__iexact=title, session_date=session_date).exists():
                raise ValidationError("A proposal with this title and proposed date has already been submitted.")
        return cleaned_data


class SignUpForm(UserCreationForm):
    """User registration form with required email and hashed password storage."""

    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'placeholder': 'student@university.edu'}))
    first_name = forms.CharField(max_length=100, required=False)
    last_name = forms.CharField(max_length=100, required=False)

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password1', 'password2']

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError("An account with this email already exists.")
        return email


class ProfilePhotoForm(forms.ModelForm):
    """Strict validator for JPG, JPEG, PNG, and WEBP profile photos up to 2 MB."""

    ALLOWED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp'}
    ALLOWED_PIL_FORMATS = {'JPEG', 'PNG', 'WEBP'}
    MAX_FILE_SIZE = 2 * 1024 * 1024  # 2 MB

    profile_photo = forms.ImageField(
        required=True,
        error_messages={'required': 'Please choose an image file (JPG, JPEG, PNG, or WEBP).'},
        widget=forms.ClearableFileInput(attrs={'accept': '.jpg,.jpeg,.png,.webp'}),
    )

    class Meta:
        model = UserProfile
        fields = ['profile_photo']

    def clean_profile_photo(self):
        photo = self.cleaned_data.get('profile_photo')
        if not photo:
            raise ValidationError("No file was uploaded.")

        if getattr(photo, 'size', 0) == 0:
            raise ValidationError("Uploaded file is empty.")

        ext = os.path.splitext(photo.name)[1].lower()
        if ext not in self.ALLOWED_EXTENSIONS:
            raise ValidationError("Invalid file format. Only JPG, JPEG, PNG, and WEBP files are allowed.")

        if photo.size > self.MAX_FILE_SIZE:
            raise ValidationError("File too large. Maximum allowed size is 2 MB.")

        try:
            photo.seek(0)
            with Image.open(photo) as img:
                img.verify()
                if img.format not in self.ALLOWED_PIL_FORMATS:
                    raise ValidationError("File content is not a valid JPG, PNG, or WEBP image.")
        except (UnidentifiedImageError, OSError, ValueError):
            raise ValidationError("Invalid or corrupted image file.")
        finally:
            photo.seek(0)

        return photo
