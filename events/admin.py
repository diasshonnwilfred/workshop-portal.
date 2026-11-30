from django.contrib import admin

from .models import UserProfile, Workshop, WorkshopProposal


@admin.register(Workshop)
class WorkshopAdmin(admin.ModelAdmin):
    list_display = ('title', 'speaker_name', 'speaker_email', 'session_date', 'venue', 'seat_limit')
    list_filter = ('session_date', 'venue')
    search_fields = ('title', 'speaker_name', 'speaker_email', 'venue')


@admin.register(WorkshopProposal)
class WorkshopProposalAdmin(admin.ModelAdmin):
    list_display = ('title', 'speaker_name', 'speaker_email', 'session_date', 'seat_limit', 'status', 'submitted_at')
    list_filter = ('status', 'session_date')
    search_fields = ('title', 'speaker_name', 'speaker_email')


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'department', 'profile_photo')
    search_fields = ('user__username', 'department')
