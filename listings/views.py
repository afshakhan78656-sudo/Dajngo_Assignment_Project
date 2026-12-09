import math
import requests
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.db.models import Avg, Count, Max, Min, Sum
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ContactForm, LocalityForm, PGForm, VisitRequestForm
from .models import Booking, Locality, NewsletterSubscriber, PG, VisitRequest


def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculate distance in kilometers between two latitude/longitude points."""
    earth_radius_km = 6371.0
    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)
    a = (
        math.sin(d_lat / 2) * math.sin(d_lat / 2)
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(d_lon / 2)
        * math.sin(d_lon / 2)
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return earth_radius_km * c


def send_sms_notification(phone, message_text):
    """Send optional SMS using Twilio REST API if credentials are configured."""
    sid = getattr(settings, 'TWILIO_ACCOUNT_SID', '')
    token = getattr(settings, 'TWILIO_AUTH_TOKEN', '')
    from_number = getattr(settings, 'TWILIO_PHONE_NUMBER', '')

    if not sid or not token or not from_number:
        return False

    # Format Indian 10-digit mobile numbers with +91
    to_number = phone
    if len(phone) == 10 and phone.isdigit():
        to_number = '+91' + phone

    url = f'https://api.twilio.com/2010-04-01/Accounts/{sid}/Messages.json'
    try:
        response = requests.post(
            url,
            data={
                'From': from_number,
                'To': to_number,
                'Body': message_text,
            },
            auth=(sid, token),
            timeout=5,
        )
        return response.status_code in (200, 201)
    except Exception:
        return False


def is_owner_user(user):
    """Check if the logged-in user belongs to the Owner role or is an admin."""
    if not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    if user.groups.filter(name='Owner').exists():
        return True
    if hasattr(user, 'profile') and user.profile.role == 'Owner':
        return True
    return False


def home(request):
    """Homepage with hero search, featured PGs, popular localities, and stats."""
    featured_pgs = PG.objects.select_related('locality', 'owner').all()[:6]
    localities = Locality.objects.annotate(pg_count=Count('pgs')).order_by('-pg_count', 'name')
    stats = PG.objects.aggregate(
        total_pgs=Count('id'),
        total_beds=Sum('available_beds'),
        min_rent=Min('monthly_rent'),
        avg_rent=Avg('monthly_rent'),
    )
    context = {
        'featured_pgs': featured_pgs,
        'localities': localities,
        'stats': stats,
    }
    return render(request, 'listings/home.html', context)


def pg_list(request):
    """List PGs with search, locality, gender, rent range, availability, and sort filters."""
    pgs = PG.objects.select_related('locality', 'owner').all()
    localities = Locality.objects.all()

    search_query = request.GET.get('q', '').strip()
    locality_id = request.GET.get('locality', '').strip()
    gender = request.GET.get('gender', '').strip()
    min_rent = request.GET.get('min_rent', '').strip()
    max_rent = request.GET.get('max_rent', '').strip()
    available_only = request.GET.get('available_only', '')
    sort_by = request.GET.get('sort', '').strip()

    if search_query:
        pgs = pgs.filter(name__icontains=search_query)

    if locality_id:
        if locality_id.isdigit():
            pgs = pgs.filter(locality_id=int(locality_id))
        else:
            pgs = pgs.filter(locality__name__icontains=locality_id)

    if gender in ['Boys', 'Girls', 'Any']:
        pgs = pgs.filter(gender_type=gender)

    if min_rent.isdigit():
        pgs = pgs.filter(monthly_rent__gte=int(min_rent))

    if max_rent.isdigit():
        pgs = pgs.filter(monthly_rent__lte=int(max_rent))

    if available_only == 'on' or available_only == '1':
        pgs = pgs.filter(available_beds__gt=0)

    if sort_by == 'rent_asc':
        pgs = pgs.order_by('monthly_rent')
    elif sort_by == 'rent_desc':
        pgs = pgs.order_by('-monthly_rent')
    elif sort_by == 'beds_desc':
        pgs = pgs.order_by('-available_beds')
    else:
        pgs = pgs.order_by('-id')

    stats = pgs.aggregate(
        total_pgs=Count('id'),
        total_beds=Sum('available_beds'),
        avg_rent=Avg('monthly_rent'),
        min_rent=Min('monthly_rent'),
        max_rent=Max('monthly_rent'),
    )

    context = {
        'pgs': pgs,
        'localities': localities,
        'stats': stats,
        'search_query': search_query,
        'selected_locality': locality_id,
        'selected_gender': gender,
        'min_rent': min_rent,
        'max_rent': max_rent,
        'available_only': available_only,
        'sort_by': sort_by,
    }
    return render(request, 'listings/pg_list.html', context)


def nearby_pgs(request):
    """Search nearby PGs using latitude, longitude, and Haversine distance."""
    lat_str = request.GET.get('lat', '').strip()
    lng_str = request.GET.get('lng', '').strip()
    radius_str = request.GET.get('radius', '10').strip()

    results = []
    searched = False
    error_message = ''

    # Quick-pick Ahmedabad locality coordinates for easy testing
    area_presets = [
        {'name': 'Satellite', 'lat': 23.0258, 'lng': 72.5074},
        {'name': 'Navrangpura', 'lat': 23.0365, 'lng': 72.5611},
        {'name': 'Bopal', 'lat': 23.0338, 'lng': 72.4631},
        {'name': 'Maninagar', 'lat': 22.9962, 'lng': 72.6033},
        {'name': 'Vastral', 'lat': 23.0016, 'lng': 72.6606},
        {'name': 'Nikol', 'lat': 23.0468, 'lng': 72.6661},
    ]

    try:
        radius_km = float(radius_str) if radius_str else 10.0
    except ValueError:
        radius_km = 10.0

    if lat_str and lng_str:
        try:
            user_lat = float(lat_str)
            user_lng = float(lng_str)
            searched = True

            all_pgs = PG.objects.select_related('locality', 'owner').all()
            for pg in all_pgs:
                if pg.latitude is not None and pg.longitude is not None:
                    distance = haversine_distance(user_lat, user_lng, pg.latitude, pg.longitude)
                    if distance <= radius_km:
                        results.append({
                            'pg': pg,
                            'distance': round(distance, 2),
                        })

            # Sort nearby PGs from closest to farthest
            results.sort(key=lambda item: item['distance'])
        except ValueError:
            error_message = 'Please enter valid numeric latitude and longitude values.'

    context = {
        'results': results,
        'searched': searched,
        'error_message': error_message,
        'lat': lat_str,
        'lng': lng_str,
        'radius': radius_str,
        'area_presets': area_presets,
    }
    return render(request, 'listings/nearby_pgs.html', context)


def pg_detail(request, pk):
    """Display full PG details, Google Map iframe, nearby PGs, and visit request form."""
    pg = get_object_or_404(PG.objects.select_related('locality', 'owner'), pk=pk)

    if request.method == 'POST':
        form = VisitRequestForm(request.POST)
        if form.is_valid():
            visit = form.save(commit=False)
            visit.pg = pg
            if request.user.is_authenticated:
                visit.user = request.user
            visit.save()

            sms_msg = f"StayFinder: Visit request received for {pg.name} on {visit.visit_date}."
            send_sms_notification(visit.phone, sms_msg)

            messages.success(
                request,
                f'Visit request submitted for {pg.name} on {visit.visit_date}. The owner will contact you soon.'
            )
            return redirect('pg_detail', pk=pg.pk)
        else:
            messages.error(request, 'Please fix the errors in the visit request form below.')
    else:
        initial_data = {}
        if request.user.is_authenticated:
            initial_data['full_name'] = request.user.get_full_name() or request.user.username
        form = VisitRequestForm(initial=initial_data)

    # Find up to 3 nearby PGs using Haversine distance
    nearby_list = []
    if pg.latitude is not None and pg.longitude is not None:
        other_pgs = PG.objects.select_related('locality').exclude(pk=pg.pk)
        for other in other_pgs:
            if other.latitude is not None and other.longitude is not None:
                dist = haversine_distance(pg.latitude, pg.longitude, other.latitude, other.longitude)
                nearby_list.append({
                    'pg': other,
                    'distance': round(dist, 2),
                })
        nearby_list.sort(key=lambda item: item['distance'])
        nearby_list = nearby_list[:3]

    amenities_list = []
    if pg.amenities:
        for item in pg.amenities.split(','):
            clean_item = item.strip()
            if clean_item:
                amenities_list.append(clean_item)

    can_edit = False
    if request.user.is_authenticated:
        if pg.owner == request.user or request.user.is_superuser:
            can_edit = True

    context = {
        'pg': pg,
        'form': form,
        'nearby_list': nearby_list,
        'amenities_list': amenities_list,
        'can_edit': can_edit,
    }
    return render(request, 'listings/pg_detail.html', context)


@login_required
def add_pg(request):
    """Allow Owners to add a new PG accommodation."""
    if not is_owner_user(request.user):
        messages.error(request, 'Only PG Owners can add a new PG listing.')
        return redirect('dashboard')

    if request.method == 'POST':
        form = PGForm(request.POST)
        if form.is_valid():
            pg = form.save(commit=False)
            pg.owner = request.user
            pg.save()
            messages.success(request, f'"{pg.name}" has been added successfully!')
            return redirect('pg_detail', pk=pg.pk)
    else:
        form = PGForm()

    return render(request, 'listings/pg_form.html', {
        'form': form,
        'page_title': 'Add New PG',
        'button_text': 'Publish PG Listing',
    })


@login_required
def edit_pg(request, pk):
    """Allow the PG Owner (or admin) to edit their PG listing."""
    pg = get_object_or_404(PG, pk=pk)

    if pg.owner != request.user and not request.user.is_superuser:
        messages.error(request, 'You do not have permission to edit this PG.')
        return redirect('pg_detail', pk=pg.pk)

    if request.method == 'POST':
        form = PGForm(request.POST, instance=pg)
        if form.is_valid():
            form.save()
            messages.success(request, f'"{pg.name}" updated successfully!')
            return redirect('pg_detail', pk=pg.pk)
    else:
        form = PGForm(instance=pg)

    return render(request, 'listings/pg_form.html', {
        'form': form,
        'pg': pg,
        'page_title': f'Edit PG: {pg.name}',
        'button_text': 'Save Changes',
    })


@login_required
def delete_pg(request, pk):
    """Allow the PG Owner (or admin) to delete their PG listing."""
    pg = get_object_or_404(PG, pk=pk)

    if pg.owner != request.user and not request.user.is_superuser:
        messages.error(request, 'You do not have permission to delete this PG.')
        return redirect('pg_detail', pk=pg.pk)

    if request.method == 'POST':
        pg_name = pg.name
        pg.delete()
        messages.success(request, f'"{pg_name}" has been deleted.')
        return redirect('owner_dashboard')

    return render(request, 'listings/pg_confirm_delete.html', {'pg': pg})


def locality_overview(request):
    """Show all Ahmedabad localities with aggregate PG statistics."""
    localities = Locality.objects.annotate(
        pg_count=Count('pgs'),
        avg_rent=Avg('pgs__monthly_rent'),
        min_rent=Min('pgs__monthly_rent'),
        max_rent=Max('pgs__monthly_rent'),
        total_beds=Sum('pgs__available_beds'),
    ).order_by('name')

    overall_stats = PG.objects.aggregate(
        total_pgs=Count('id'),
        total_beds=Sum('available_beds'),
        avg_rent=Avg('monthly_rent'),
        min_rent=Min('monthly_rent'),
        max_rent=Max('monthly_rent'),
    )

    context = {
        'localities': localities,
        'overall_stats': overall_stats,
        'can_add_locality': is_owner_user(request.user),
    }
    return render(request, 'listings/locality_overview.html', context)


@login_required
def add_locality(request):
    """Allow Owners or Admins to add a new locality using LocalityForm."""
    if not is_owner_user(request.user):
        messages.error(request, 'Only Owners or Admins can add a new locality.')
        return redirect('locality_overview')

    if request.method == 'POST':
        form = LocalityForm(request.POST)
        if form.is_valid():
            locality = form.save()
            messages.success(request, f'Locality "{locality.name}" added successfully.')
            return redirect('locality_overview')
    else:
        form = LocalityForm()

    return render(request, 'listings/locality_form.html', {'form': form})


@login_required
def reserve_bed(request, pk):
    """Create a Pending booking for a PG bed (token amount ₹1,000)."""
    pg = get_object_or_404(PG, pk=pk)

    if request.method != 'POST':
        return redirect('pg_detail', pk=pg.pk)

    if pg.available_beds <= 0:
        messages.error(request, 'Sorry, no beds are currently available in this PG.')
        return redirect('pg_detail', pk=pg.pk)

    booking = Booking.objects.create(
        tenant=request.user,
        pg=pg,
        token_amount=1000,
        status='Pending',
    )
    messages.info(request, f'Booking #{booking.id} created! Complete the ₹1,000 token payment to confirm your bed.')
    return redirect('booking_detail', pk=booking.pk)


@login_required
def booking_detail(request, pk):
    """Show booking summary and Pay Now option."""
    booking = get_object_or_404(Booking.objects.select_related('pg', 'pg__locality', 'tenant'), pk=pk)

    if booking.tenant != request.user and booking.pg.owner != request.user and not request.user.is_superuser:
        messages.error(request, 'You do not have permission to view this booking.')
        return redirect('dashboard')

    stripe_secret = getattr(settings, 'STRIPE_SECRET_KEY', '')
    stripe_test_ready = bool(stripe_secret and stripe_secret.startswith('sk_test_'))

    context = {
        'booking': booking,
        'stripe_test_ready': stripe_test_ready,
    }
    return render(request, 'listings/booking_detail.html', context)


@login_required
def pay_booking(request, pk):
    """Initiate Stripe TEST MODE checkout, or simulate payment when keys are absent."""
    booking = get_object_or_404(Booking, pk=pk, tenant=request.user)

    if request.method != 'POST':
        return redirect('booking_detail', pk=booking.pk)

    if booking.status == 'Paid':
        messages.info(request, 'This booking is already paid.')
        return redirect('booking_detail', pk=booking.pk)

    if booking.pg.available_beds <= 0:
        messages.error(request, 'Sorry, beds in this PG ran out before payment.')
        return redirect('booking_detail', pk=booking.pk)

    stripe_secret = getattr(settings, 'STRIPE_SECRET_KEY', '')
    payment_mode = request.POST.get('payment_mode', 'stripe')

    # Never allow live Stripe keys
    if stripe_secret.startswith('sk_live_'):
        messages.error(request, 'Live Stripe keys are blocked. Only Stripe TEST MODE keys (sk_test_) are allowed.')
        return redirect('booking_detail', pk=booking.pk)

    # Simulated test payment when Stripe credentials are not configured
    if payment_mode == 'demo' or not stripe_secret.startswith('sk_test_'):
        booking.stripe_session_id = f'demo_test_session_{booking.id}'
        booking.save()
        return redirect('payment_success', pk=booking.pk)

    # Stripe Checkout Session in TEST MODE
    success_url = request.build_absolute_uri(f'/bookings/{booking.pk}/success/')
    cancel_url = request.build_absolute_uri(f'/bookings/{booking.pk}/cancel/')

    try:
        try:
            import stripe
            stripe.api_key = stripe_secret
            session = stripe.checkout.Session.create(
                payment_method_types=['card'],
                mode='payment',
                line_items=[{
                    'price_data': {
                        'currency': 'inr',
                        'product_data': {
                            'name': f'StayFinder Bed Token - {booking.pg.name}',
                            'description': f'Token amount for {booking.pg.locality.name}, Ahmedabad',
                        },
                        'unit_amount': booking.token_amount * 100,
                    },
                    'quantity': 1,
                }],
                success_url=success_url,
                cancel_url=cancel_url,
            )
            booking.stripe_session_id = session.id
            booking.save()
            return redirect(session.url)
        except ImportError:
            # Fallback using Stripe REST API via requests if stripe package is not installed
            response = requests.post(
                'https://api.stripe.com/v1/checkout/sessions',
                auth=(stripe_secret, ''),
                data={
                    'payment_method_types[0]': 'card',
                    'mode': 'payment',
                    'line_items[0][price_data][currency]': 'inr',
                    'line_items[0][price_data][product_data][name]': f'StayFinder Bed Token - {booking.pg.name}',
                    'line_items[0][price_data][unit_amount]': str(booking.token_amount * 100),
                    'line_items[0][quantity]': '1',
                    'success_url': success_url,
                    'cancel_url': cancel_url,
                },
                timeout=10,
            )
            data = response.json()
            if response.status_code == 200 and 'url' in data:
                booking.stripe_session_id = data.get('id', '')
                booking.save()
                return redirect(data['url'])
            messages.error(request, 'Could not connect to Stripe Test Checkout. You can use Test Demo Payment instead.')
            return redirect('booking_detail', pk=booking.pk)
    except Exception:
        messages.error(request, 'Payment gateway error occurred. Try Test Demo Payment or check your Stripe test key.')
        return redirect('booking_detail', pk=booking.pk)


@login_required
def payment_success(request, pk):
    """Mark booking as Paid and reduce available_beds only once."""
    booking = get_object_or_404(Booking, pk=pk, tenant=request.user)

    if not booking.beds_reduced:
        pg = booking.pg
        if pg.available_beds > 0:
            pg.available_beds = pg.available_beds - 1
            pg.save()
        booking.status = 'Paid'
        booking.beds_reduced = True
        booking.save()

        # Optional email confirmation
        if request.user.email:
            try:
                send_mail(
                    subject=f'StayFinder Booking Confirmed - {pg.name}',
                    message=(
                        f'Hello {request.user.username},\n\n'
                        f'Your token payment of Rs. {booking.token_amount} for {pg.name} '
                        f'({pg.locality.name}) is confirmed!\n'
                        f'Booking ID: #{booking.id}\n\n'
                        f'Thank you for choosing StayFinder.'
                    ),
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[request.user.email],
                    fail_silently=True,
                )
            except Exception:
                pass

    return render(request, 'listings/payment_success.html', {'booking': booking})


@login_required
def payment_cancel(request, pk):
    """Handle cancelled payment without reducing available beds."""
    booking = get_object_or_404(Booking, pk=pk, tenant=request.user)

    if booking.status == 'Pending':
        booking.status = 'Failed'
        booking.save()

    return render(request, 'listings/payment_cancel.html', {'booking': booking})


@login_required
def my_bookings(request):
    """Show the logged-in user's booking history."""
    bookings = Booking.objects.select_related('pg', 'pg__locality').filter(tenant=request.user)
    return render(request, 'listings/my_bookings.html', {'bookings': bookings})


def about(request):
    """About StayFinder page with live database stats."""
    stats = PG.objects.aggregate(
        total_pgs=Count('id'),
        total_beds=Sum('available_beds'),
        avg_rent=Avg('monthly_rent'),
    )
    localities_count = Locality.objects.count()
    return render(request, 'listings/about.html', {
        'stats': stats,
        'localities_count': localities_count,
    })


def contact(request):
    """Contact Us page saving messages in the database."""
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            contact_msg = form.save()
            try:
                send_mail(
                    subject=f'StayFinder Contact Received: {contact_msg.subject}',
                    message=f'Hi {contact_msg.name},\n\nThank you for contacting StayFinder. We received your message and will reply soon.',
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[contact_msg.email],
                    fail_silently=True,
                )
            except Exception:
                pass
            messages.success(request, 'Thank you! Your message has been sent to the StayFinder team.')
            return redirect('contact')
    else:
        form = ContactForm()

    return render(request, 'listings/contact.html', {'form': form})


def subscribe_newsletter(request):
    """Subscribe an email to the StayFinder newsletter and send a welcome email."""
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        if not email or '@' not in email:
            messages.error(request, 'Please enter a valid email address for the newsletter.')
        else:
            subscriber, created = NewsletterSubscriber.objects.get_or_create(email=email)
            if created:
                try:
                    send_mail(
                        subject='Welcome to StayFinder Newsletter!',
                        message=(
                            'Hello!\n\n'
                            'Thank you for subscribing to StayFinder updates. '
                            'You will receive alerts about new affordable PGs and hostels in Ahmedabad.\n\n'
                            'StayFinder - Find Your Perfect Stay, Feel at Home.'
                        ),
                        from_email=settings.DEFAULT_FROM_EMAIL,
                        recipient_list=[email],
                        fail_silently=True,
                    )
                except Exception:
                    pass
                messages.success(request, f'{email} subscribed to StayFinder newsletter!')
            else:
                messages.info(request, f'{email} is already subscribed to our newsletter.')

    next_url = request.META.get('HTTP_REFERER') or '/'
    return redirect(next_url)
