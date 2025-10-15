from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.admin.views.decorators import staff_member_required

from .models import College, Event, Registration, CustomUser


# ──────────────────────────────────────────────────────────────
# Helpers
# ──────────────────────────────────────────────────────────────
def is_admin(user):
    return user.is_staff


# ──────────────────────────────────────────────────────────────
# Public Views
# ──────────────────────────────────────────────────────────────

def index(request):
    colleges = College.objects.all()
    return render(request, 'index.html', {'colleges': colleges})


def explore_colleges(request):
    colleges = College.objects.all()
    return render(request, 'explore_college.html', {'colleges': colleges})


def college_events(request, college_id):
    college = get_object_or_404(College, id=college_id)
    events = Event.objects.filter(college=college)
    return render(request, 'college_events.html', {'college': college, 'events': events})


def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        try:
            user_obj = CustomUser.objects.get(email=email)
            user = authenticate(request, username=user_obj.username, password=password)
        except CustomUser.DoesNotExist:
            user = None

        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid email or password.')

    return render(request, 'login.html')


def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        phone_number = request.POST.get('phone_number')
        college_id = request.POST.get('college')

        if CustomUser.objects.filter(email=email).exists():
            messages.error(request, 'Email is already registered.')
            return redirect('register')

        college = get_object_or_404(College, id=college_id) if college_id else None

        user = CustomUser.objects.create_user(
            username=username,
            email=email,
            password=password,
            phone_number=phone_number or '',
            college=college,
            role='student'  # Default to student
        )
        messages.success(request, 'Account created! Please log in.')
        return redirect('login')

    colleges = College.objects.all()
    return render(request, 'register.html', {'colleges': colleges})


@login_required
def dashboard(request):
    registered_events = Event.objects.filter(event_registrations__user=request.user)
    return render(request, 'dashboard.html', {
        'registered_events': registered_events,
        'user_name': request.user.username,
    })


@login_required
def user_register_event(request, event_id):
    event = get_object_or_404(Event, pk=event_id)

    if request.method == 'POST':
        if not Registration.objects.filter(user=request.user, event=event).exists():
            Registration.objects.create(user=request.user, event=event)
            messages.success(request, f'Successfully registered for {event.title}!')
            return redirect('dashboard')
        else:
            messages.warning(request, 'You are already registered for this event.')

    return render(request, 'event_detail.html', {'event': event})


@login_required
def register_event(request, event_id):
    event = get_object_or_404(Event, pk=event_id)

    if request.method == 'POST':
        if not Registration.objects.filter(user=request.user, event=event).exists():
            Registration.objects.create(user=request.user, event=event)
            messages.success(request, f'Successfully registered for {event.title}!')
            return redirect('dashboard')
        else:
            messages.warning(request, 'You are already registered for this event.')

    return render(request, 'event_detail.html', {'event': event})


def logout_view(request):
    logout(request)
    return redirect('login')


# ──────────────────────────────────────────────────────────────
# Admin Views
# ──────────────────────────────────────────────────────────────

def admin_login(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if user.is_staff:
                login(request, user)
                return redirect("admin_dashboard")
            form.add_error(None, "You must be staff to access the admin panel")
    else:
        form = AuthenticationForm()
    return render(request, "admin_login.html", {"form": form})


@user_passes_test(is_admin, login_url="admin_login")
def admin_dashboard(request):
    colleges = College.objects.all()
    events = Event.objects.select_related("college").all()
    return render(request, "admin_dashboard.html", {
        "colleges": colleges,
        "events": events,
    })


@user_passes_test(is_admin, login_url="admin_login")
def admin_logout(request):
    logout(request)
    return redirect("admin_login")


@user_passes_test(is_admin, login_url="admin_login")
def add_event(request):
    if request.method == "POST":
        Event.objects.create(
            title=request.POST.get("title"),
            description=request.POST.get("description"),
            date=request.POST.get("date"),
            time=request.POST.get("time"),
            venue=request.POST.get("venue"),
            college_id=request.POST.get("college_id"),
            organizer=request.user
        )
        return redirect("admin_dashboard")
    colleges = College.objects.all()
    return render(request, "add_event.html", {"colleges": colleges})


@user_passes_test(is_admin, login_url="admin_login")
def edit_event(request, event_id):
    event = get_object_or_404(Event, pk=event_id)
    if request.method == "POST":
        event.title = request.POST.get("title")
        event.description = request.POST.get("description")
        event.date = request.POST.get("date")
        event.time = request.POST.get("time")
        event.venue = request.POST.get("venue")
        event.college_id = request.POST.get("college_id")
        event.save()
        return redirect("admin_dashboard")
    colleges = College.objects.all()
    return render(request, "edit_event.html", {"event": event, "colleges": colleges})


@user_passes_test(is_admin, login_url="admin_login")
def delete_event(request, event_id):
    get_object_or_404(Event, pk=event_id).delete()
    return redirect("admin_dashboard")


@user_passes_test(is_admin, login_url="admin_login")
def edit_college(request, college_id):
    college = get_object_or_404(College, pk=college_id)
    if request.method == "POST":
        college.name = request.POST.get("name")
        college.save()
        return redirect("admin_dashboard")
    return render(request, "edit_college.html", {"college": college})


@user_passes_test(is_admin, login_url="admin_login")
def delete_college(request, college_id):
    get_object_or_404(College, pk=college_id).delete()
    return redirect("admin_dashboard")


def event_detail(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    return render(request, 'event_detail.html', {'event': event})
