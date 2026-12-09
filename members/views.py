
import datetime
import random
import urllib.parse
import requests

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group, Permission, User
from django.contrib.contenttypes.models import ContentType
from django.core.mail import send_mail
from django.db.models import Avg, Count, Sum
from django.shortcuts import redirect, render
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme

from listings.models import Booking, Locality, PG, VisitRequest
from .forms import SignupForm, LoginForm, ForgotPasswordForm, VerifyOTPForm
from .models import PasswordResetOTP, UserProfile


# ---------------------------------
# OWNER AND TENANT GROUP
# ---------------------------------

def setup_user_groups():

    owner_group, created = Group.objects.get_or_create(name='Owner')
    tenant_group, created = Group.objects.get_or_create(name='Tenant')

    content_type = ContentType.objects.get_for_model(PG)

    pg_perms = Permission.objects.filter(
        content_type=content_type,
        codename__in=[
            'add_pg',
            'change_pg',
            'delete_pg',
            'view_pg'
        ]
    )

    for perm in pg_perms:
        owner_group.permissions.add(perm)

    return owner_group, tenant_group


def get_user_role(user):

    if user.is_superuser:
        return 'Owner'

    if user.groups.filter(name='Owner').exists():
        return 'Owner'

    if hasattr(user, 'profile'):
        return user.profile.role

    return 'Tenant'


# ---------------------------------
# SIGNUP
# ---------------------------------

def signup_view(request):

    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':

        form = SignupForm(request.POST)

        if form.is_valid():

            user = form.save(commit=False)
            user.email = form.cleaned_data['email']
            user.save()

            role = form.cleaned_data['role']

            UserProfile.objects.create(
                user=user,
                role=role
            )

            owner_group, tenant_group = setup_user_groups()

            if role == 'Owner':
                user.groups.add(owner_group)
            else:
                user.groups.add(tenant_group)

            login(request, user)

            request.session['user_role'] = role
            request.session['email'] = user.email

            messages.success(
                request,
                'Signup Successfully!'
            )

            return redirect('dashboard')

        else:
            messages.error(request, 'Please correct the signup details.')

    else:
        form = SignupForm()

    google_enabled = bool(
        getattr(settings, 'GOOGLE_CLIENT_ID', '') and
        getattr(settings, 'GOOGLE_CLIENT_SECRET', '')
    )

    return render(request, 'members/signup.html', {
        'form': form,
        'google_enabled': google_enabled
    })


# ---------------------------------
# LOGIN
# ---------------------------------

def login_view(request):

    if request.user.is_authenticated:
        return redirect('dashboard')

    next_url = request.GET.get('next', '') or request.POST.get('next', '')

    if request.method == 'POST':

        form = LoginForm(request.POST)

        if form.is_valid():

            username = form.cleaned_data['username']
            password = form.cleaned_data['password']

            user = authenticate(
                request,
                username=username,
                password=password
            )

            if user is not None:

                login(request, user)

                role = get_user_role(user)

                request.session['user_role'] = role
                request.session['email'] = user.email

                messages.success(
                    request,
                    'Login Successfully!'
                )

                if next_url and url_has_allowed_host_and_scheme(
                    next_url,
                    allowed_hosts={request.get_host()}
                ):
                    return redirect(next_url)

                return redirect('dashboard')

            else:
                messages.error(
                    request,
                    'Username or Password does not match!'
                )

    else:
        form = LoginForm()

    google_enabled = bool(
        getattr(settings, 'GOOGLE_CLIENT_ID', '') and
        getattr(settings, 'GOOGLE_CLIENT_SECRET', '')
    )

    return render(request, 'members/login.html', {
        'form': form,
        'next': next_url,
        'google_enabled': google_enabled
    })


# ---------------------------------
# LOGOUT
# ---------------------------------

@login_required
def logout_view(request):

    logout(request)

    messages.success(
        request,
        'Logout Successfully!'
    )

    return redirect('home')


# ---------------------------------
# DASHBOARD
# ---------------------------------

@login_required
def dashboard(request):

    role = get_user_role(request.user)

    request.session['user_role'] = role

    if role == 'Owner':
        return redirect('owner_dashboard')

    return redirect('tenant_dashboard')


# ---------------------------------
# OWNER DASHBOARD
# ---------------------------------

@login_required
def owner_dashboard(request):

    role = get_user_role(request.user)

    if role != 'Owner':
        messages.error(request, 'You are not an Owner!')
        return redirect('tenant_dashboard')

    my_pgs = PG.objects.select_related(
        'locality'
    ).filter(owner=request.user)

    owner_bookings = Booking.objects.select_related(
        'pg',
        'tenant'
    ).filter(pg__owner=request.user)

    visit_requests = VisitRequest.objects.select_related(
        'pg'
    ).filter(pg__owner=request.user)[:10]

    stats = my_pgs.aggregate(
        total_pgs=Count('id'),
        total_beds=Sum('available_beds'),
        avg_rent=Avg('monthly_rent')
    )

    context = {
        'my_pgs': my_pgs,
        'owner_bookings': owner_bookings,
        'visit_requests': visit_requests,
        'stats': stats
    }

    return render(
        request,
        'members/owner_dashboard.html',
        context
    )


# ---------------------------------
# TENANT DASHBOARD
# ---------------------------------

@login_required
def tenant_dashboard(request):

    search_query = request.GET.get('q', '').strip()
    locality_id = request.GET.get('locality', '').strip()

    available_pgs = PG.objects.select_related(
        'locality'
    ).filter(available_beds__gt=0)

    if search_query:
        available_pgs = available_pgs.filter(
            name__icontains=search_query
        )

    if locality_id.isdigit():
        available_pgs = available_pgs.filter(
            locality_id=int(locality_id)
        )

    available_pgs = available_pgs[:6]

    localities = Locality.objects.all()

    my_bookings = Booking.objects.select_related(
        'pg',
        'pg__locality'
    ).filter(tenant=request.user)

    context = {
        'available_pgs': available_pgs,
        'localities': localities,
        'my_bookings': my_bookings,
        'search_query': search_query,
        'selected_locality': locality_id
    }

    return render(
        request,
        'members/tenant_dashboard.html',
        context
    )


# ---------------------------------
# FORGOT PASSWORD
# ---------------------------------

def forgot_password(request):

    if request.method == 'POST':

        form = ForgotPasswordForm(request.POST)

        if form.is_valid():

            email = form.cleaned_data['email'].strip()

            user = User.objects.filter(
                email=email
            ).first()

            if user is None:

                messages.error(
                    request,
                    'Email does not exist!'
                )

            else:

                otp_code = str(random.randint(100000, 999999))

                PasswordResetOTP.objects.create(
                    user=user,
                    otp=otp_code
                )

                try:

                    send_mail(
                        subject='StayFinder Forgot Password OTP',

                        message=(
                            f'Hi {user.username},\n\n'
                            f'Your OTP is: {otp_code}\n'
                            f'This OTP is valid for 15 minutes.\n\n'
                            f'Thank you,\nStayFinder'
                        ),

                        from_email=settings.DEFAULT_FROM_EMAIL,

                        recipient_list=[email],

                        fail_silently=False
                    )

                    request.session['reset_email'] = email

                    messages.success(
                        request,
                        'OTP sent successfully to your email!'
                    )

                    return redirect('verify_otp')

                except Exception as e:

                    messages.error(
                        request,
                        'Email sending failed. Please check email settings.'
                    )

    else:
        form = ForgotPasswordForm()

    return render(
        request,
        'members/forgot_password.html',
        {'form': form}
    )


# ---------------------------------
# VERIFY OTP
# ---------------------------------

def verify_otp(request):

    saved_email = request.session.get('reset_email', '')

    if not saved_email:
        messages.error(request, 'Please request OTP first.')
        return redirect('forgot_password')

    if request.method == 'POST':

        form = VerifyOTPForm(request.POST)

        if form.is_valid():

            email = form.cleaned_data['email'].strip()
            otp_code = form.cleaned_data['otp'].strip()
            new_password = form.cleaned_data['new_password']

            if email != saved_email:

                messages.error(
                    request,
                    'Email does not match!'
                )

            else:

                user = User.objects.filter(
                    email=email
                ).first()

                if user is None:

                    messages.error(
                        request,
                        'User does not exist!'
                    )

                else:

                    otp_record = PasswordResetOTP.objects.filter(
                        user=user,
                        otp=otp_code,
                        is_used=False
                    ).order_by('-created_at').first()

                    if otp_record is None:

                        messages.error(
                            request,
                            'Invalid OTP!'
                        )

                    else:

                        expiry_time = (
                            otp_record.created_at +
                            datetime.timedelta(minutes=15)
                        )

                        if timezone.now() > expiry_time:

                            messages.error(
                                request,
                                'OTP Expired! Please request a new OTP.'
                            )

                        else:

                            user.set_password(new_password)
                            user.save()

                            otp_record.is_used = True
                            otp_record.save()

                            request.session.pop('reset_email', None)

                            messages.success(
                                request,
                                'Password Changed Successfully!'
                            )

                            return redirect('login')

    else:

        form = VerifyOTPForm(
            initial={'email': saved_email}
        )

    return render(
        request,
        'members/verify_otp.html',
        {'form': form}
    )


# ---------------------------------
# CHANGE PASSWORD
# ---------------------------------

@login_required
def change_password(request):

    if request.method == 'POST':

        old_password = request.POST.get('old_password', '')
        new_password = request.POST.get('new_password', '')
        confirm_password = request.POST.get('confirm_password', '')

        if request.user.check_password(old_password):

            if new_password == confirm_password:

                if len(new_password) >= 8:

                    request.user.set_password(new_password)
                    request.user.save()

                    # Keep user logged in after password change
                    from django.contrib.auth import update_session_auth_hash
                    update_session_auth_hash(request, request.user)

                    messages.success(
                        request,
                        'Password Changed Successfully!'
                    )

                    return redirect('dashboard')

                else:

                    messages.error(
                        request,
                        'Password must contain at least 8 characters!'
                    )

            else:

                messages.error(
                    request,
                    'New Password and Confirm Password do not match!'
                )

        else:

            messages.error(
                request,
                'Old Password is incorrect!'
            )

    return render(
        request,
        'members/change_password.html'
    )


# ---------------------------------
# GOOGLE LOGIN
# ---------------------------------

def google_login(request):

    client_id = getattr(settings, 'GOOGLE_CLIENT_ID', '')
    client_secret = getattr(settings, 'GOOGLE_CLIENT_SECRET', '')

    if not client_id or not client_secret:

        messages.error(
            request,
            'Google Login is not configured!'
        )

        return redirect('login')

    state = str(random.randint(100000, 999999))

    request.session['google_state'] = state

    redirect_uri = request.build_absolute_uri(
        '/members/google-callback/'
    )

    params = {
        'client_id': client_id,
        'redirect_uri': redirect_uri,
        'response_type': 'code',
        'scope': 'openid email profile',
        'state': state
    }

    auth_url = (
        'https://accounts.google.com/o/oauth2/v2/auth?'
        + urllib.parse.urlencode(params)
    )

    return redirect(auth_url)


# ---------------------------------
# GOOGLE CALLBACK
# ---------------------------------

def google_callback(request):

    client_id = getattr(settings, 'GOOGLE_CLIENT_ID', '')
    client_secret = getattr(settings, 'GOOGLE_CLIENT_SECRET', '')

    code = request.GET.get('code', '')
    state = request.GET.get('state', '')

    saved_state = request.session.pop('google_state', None)

    if not client_id or not client_secret or not code:

        messages.error(
            request,
            'Google Login failed!'
        )

        return redirect('login')

    if not saved_state or state != saved_state:

        messages.error(
            request,
            'Invalid Google login request!'
        )

        return redirect('login')

    redirect_uri = request.build_absolute_uri(
        '/members/google-callback/'
    )

    try:

        token_response = requests.post(
            'https://oauth2.googleapis.com/token',

            data={
                'code': code,
                'client_id': client_id,
                'client_secret': client_secret,
                'redirect_uri': redirect_uri,
                'grant_type': 'authorization_code'
            },

            timeout=10
        )

        token_response.raise_for_status()

        token_data = token_response.json()

        access_token = token_data.get('access_token')

        if not access_token:
            messages.error(request, 'Google token verification failed!')
            return redirect('login')

        user_info_response = requests.get(
            'https://www.googleapis.com/oauth2/v2/userinfo',

            headers={
                'Authorization': f'Bearer {access_token}'
            },

            timeout=10
        )

        user_info_response.raise_for_status()

        user_info = user_info_response.json()

        email = user_info.get('email', '').strip()

        if not email or not user_info.get('verified_email'):
            messages.error(request, 'Google email is not verified!')
            return redirect('login')

        user = User.objects.filter(
            email=email
        ).first()

        if user is None:

            base_username = email.split('@')[0]

            username = base_username
            counter = 1

            while User.objects.filter(username=username).exists():

                username = f'{base_username}{counter}'
                counter += 1

            user = User.objects.create_user(
                username=username,
                email=email
            )

            user.set_unusable_password()
            user.save()

            UserProfile.objects.create(
                user=user,
                role='Tenant'
            )

            owner_group, tenant_group = setup_user_groups()

            user.groups.add(tenant_group)

        login(request, user)

        role = get_user_role(user)

        request.session['user_role'] = role
        request.session['email'] = user.email

        messages.success(
            request,
            'Google Login Successfully!'
        )

        return redirect('dashboard')

    except Exception:

        messages.error(
            request,
            'Google Login failed! Please try again.'
        )

        return redirect('login')
