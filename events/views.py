import os
from datetime import date

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import ProfilePhotoForm, SignUpForm, WorkshopForm, WorkshopProposalForm
from .models import UserProfile, Workshop, WorkshopProposal


def home(request):
    """Display the portal introduction and up to 6 upcoming workshops."""
    upcoming_workshops = Workshop.objects.filter(session_date__gte=date.today()).order_by('session_date')[:6]
    return render(request, 'events/home.html', {
        'upcoming_workshops': upcoming_workshops,
    })


def workshop_list(request):
    """Display all workshops paginated at 5 records per page."""
    workshops = Workshop.objects.all()
    paginator = Paginator(workshops, 5)
    page_number = request.GET.get('page', 1)

    try:
        page_obj = paginator.page(page_number)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)

    return render(request, 'events/workshop_list.html', {
        'page_obj': page_obj,
        'paginator': paginator,
    })


def workshop_detail(request, pk):
    """Display details for a single workshop."""
    workshop = get_object_or_404(Workshop, pk=pk)
    return render(request, 'events/workshop_detail.html', {'workshop': workshop})


@login_required
def workshop_create(request):
    """Create a new workshop using Django ORM and WorkshopForm validation."""
    if request.method == 'POST':
        form = WorkshopForm(request.POST)
        if form.is_valid():
            workshop = form.save(commit=False)
            workshop.created_by = request.user
            workshop.save()
            messages.success(request, f"Workshop '{workshop.title}' created successfully.")
            return redirect('workshop_list')
        messages.error(request, "Please fix the validation errors below.")
    else:
        form = WorkshopForm()

    return render(request, 'events/workshop_form.html', {
        'form': form,
        'page_heading': 'Create New Workshop',
        'submit_label': 'Create Workshop',
    })


@login_required
def workshop_update(request, pk):
    """Update an existing workshop record."""
    workshop = get_object_or_404(Workshop, pk=pk)
    if request.method == 'POST':
        form = WorkshopForm(request.POST, instance=workshop)
        if form.is_valid():
            form.save()
            messages.success(request, f"Workshop '{workshop.title}' updated successfully.")
            return redirect('workshop_detail', pk=workshop.pk)
        messages.error(request, "Please fix the validation errors below.")
    else:
        form = WorkshopForm(instance=workshop)

    return render(request, 'events/workshop_form.html', {
        'form': form,
        'workshop': workshop,
        'page_heading': f'Edit Workshop: {workshop.title}',
        'submit_label': 'Save Changes',
    })


@login_required
def workshop_delete(request, pk):
    """Confirm and delete an existing workshop record."""
    workshop = get_object_or_404(Workshop, pk=pk)
    if request.method == 'POST':
        title = workshop.title
        workshop.delete()
        messages.success(request, f"Workshop '{title}' was deleted.")
        return redirect('workshop_list')

    return render(request, 'events/workshop_confirm_delete.html', {'workshop': workshop})


def signup_view(request):
    """Register a new user with hashed password storage and sign them in."""
    if request.user.is_authenticated:
        return redirect('profile')

    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome, {user.username}! Your account has been created.")
            return redirect('profile')
        messages.error(request, "Please correct the signup errors below.")
    else:
        form = SignUpForm()

    return render(request, 'events/signup.html', {'form': form})


def login_view(request):
    """Authenticate an existing user and start a session."""
    if request.user.is_authenticated:
        return redirect('profile')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"Signed in as {user.username}.")
                next_url = request.POST.get('next') or request.GET.get('next')
                return redirect(next_url or 'home')
        messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()

    return render(request, 'events/login.html', {'form': form})


@require_POST
def logout_view(request):
    """End the current user session via POST."""
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('home')


@login_required
def profile_view(request):
    """Display user profile and handle validated profile photo upload/replacement."""
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    old_photo_path = profile.profile_photo.path if profile.profile_photo and os.path.isfile(profile.profile_photo.path) else None

    if request.method == 'POST':
        form = ProfilePhotoForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            updated_profile = form.save()
            if old_photo_path and updated_profile.profile_photo and old_photo_path != updated_profile.profile_photo.path:
                try:
                    os.remove(old_photo_path)
                except OSError:
                    pass
            messages.success(request, "Profile photo updated successfully.")
            return redirect('profile')
        messages.error(request, "Profile photo upload failed. Please check the requirements below.")
    else:
        form = ProfilePhotoForm(instance=profile)

    return render(request, 'events/profile.html', {
        'profile': profile,
        'form': form,
    })


def proposal_list(request):
    """Display submitted workshop proposals ordered by most recent."""
    proposals = WorkshopProposal.objects.all()
    paginator = Paginator(proposals, 5)
    page_number = request.GET.get('page', 1)

    try:
        page_obj = paginator.page(page_number)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)

    return render(request, 'events/proposal_list.html', {
        'page_obj': page_obj,
        'paginator': paginator,
    })


def proposal_create(request):
    """Allow participants/users to submit a validated workshop proposal."""
    if request.method == 'POST':
        form = WorkshopProposalForm(request.POST)
        if form.is_valid():
            proposal = form.save(commit=False)
            if request.user.is_authenticated:
                proposal.submitted_by = request.user
            proposal.save()
            messages.success(
                request,
                f"Proposal '{proposal.title}' submitted successfully and is pending review.",
            )
            return redirect('proposal_list')
        messages.error(request, "Please fix the proposal validation errors below.")
    else:
        form = WorkshopProposalForm()

    return render(request, 'events/proposal_form.html', {'form': form})
