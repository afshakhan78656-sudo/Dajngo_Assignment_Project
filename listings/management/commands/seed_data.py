from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from listings.models import Locality, PG
from members.models import UserProfile
from members.views import setup_user_groups


class Command(BaseCommand):
    help = 'Create Owner/Tenant groups, sample users, Ahmedabad localities, and 12 sample PGs.'

    def handle(self, *args, **options):
        owner_group, tenant_group = setup_user_groups()

        # Create demo Owner user
        owner1, created = User.objects.get_or_create(
            username='rajesh_owner',
            defaults={'email': 'rajesh@stayfinder.local', 'first_name': 'Rajesh', 'last_name': 'Patel'}
        )
        if created:
            owner1.set_password('owner12345')
            owner1.save()
        UserProfile.objects.get_or_create(user=owner1, defaults={'role': 'Owner', 'phone': '9876543210'})
        owner1.groups.add(owner_group)

        # Create second demo Owner user
        owner2, created = User.objects.get_or_create(
            username='meera_owner',
            defaults={'email': 'meera@stayfinder.local', 'first_name': 'Meera', 'last_name': 'Shah'}
        )
        if created:
            owner2.set_password('owner12345')
            owner2.save()
        UserProfile.objects.get_or_create(user=owner2, defaults={'role': 'Owner', 'phone': '9898765432'})
        owner2.groups.add(owner_group)

        # Create demo Tenant user
        tenant1, created = User.objects.get_or_create(
            username='aarav_student',
            defaults={'email': 'aarav@stayfinder.local', 'first_name': 'Aarav', 'last_name': 'Mehta'}
        )
        if created:
            tenant1.set_password('student12345')
            tenant1.save()
        UserProfile.objects.get_or_create(user=tenant1, defaults={'role': 'Tenant', 'phone': '9765432109'})
        tenant1.groups.add(tenant_group)

        # Create Ahmedabad Localities
        locality_names = [
            'Satellite',
            'Bopal',
            'Maninagar',
            'Vastral',
            'Nikol',
            'Navrangpura',
        ]
        locality_map = {}
        for name in locality_names:
            loc, _ = Locality.objects.get_or_create(name=name, city='Ahmedabad')
            locality_map[name] = loc

        # 12 Sample PG records across Ahmedabad
        sample_pgs = [
            {
                'name': 'Sunrise Boys PG',
                'locality': 'Satellite',
                'monthly_rent': 7500,
                'gender_type': 'Boys',
                'available_beds': 6,
                'owner': owner1,
                'latitude': 23.0258,
                'longitude': 72.5074,
                'address': 'Near Jodhpur Cross Road, Satellite, Ahmedabad',
                'amenities': 'WiFi, 3 Time Meals, Laundry, CCTV, Drinking Water',
                'description': 'Clean twin and triple sharing rooms close to Star Bazaar and BRTS stop.',
                'image_choice': 'pg_room_2.svg',
            },
            {
                'name': 'Aashirwad Girls Hostel',
                'locality': 'Navrangpura',
                'monthly_rent': 9500,
                'gender_type': 'Girls',
                'available_beds': 4,
                'owner': owner2,
                'latitude': 23.0365,
                'longitude': 72.5611,
                'address': 'Opposite Gujarat University Gate, Navrangpura, Ahmedabad',
                'amenities': 'AC Rooms, WiFi, Homemade Meals, Biometric Gate, Study Table',
                'description': 'Safe and peaceful girls PG walking distance from Gujarat University and HL College.',
                'image_choice': 'pg_room_4.svg',
            },
            {
                'name': 'Shreeji Student Residency',
                'locality': 'Bopal',
                'monthly_rent': 6500,
                'gender_type': 'Boys',
                'available_beds': 8,
                'owner': owner1,
                'latitude': 23.0338,
                'longitude': 72.4631,
                'address': 'Near Bopal Cross Road, South Bopal, Ahmedabad',
                'amenities': 'WiFi, Meals, Two-Wheeler Parking, Housekeeping',
                'description': 'Spacious rooms with airy balconies and quick access to SG Highway.',
                'image_choice': 'pg_room_1.svg',
            },
            {
                'name': 'Kankaria Lakeview PG',
                'locality': 'Maninagar',
                'monthly_rent': 5500,
                'gender_type': 'Boys',
                'available_beds': 5,
                'owner': owner1,
                'latitude': 22.9962,
                'longitude': 72.6033,
                'address': 'Near Maninagar Railway Station, Ahmedabad',
                'amenities': 'WiFi, Tiffin Service, RO Water, Power Backup',
                'description': 'Budget-friendly boys PG near Maninagar station and Kankaria Lake.',
                'image_choice': 'pg_room_3.svg',
            },
            {
                'name': 'Saraswati Girls Stay',
                'locality': 'Satellite',
                'monthly_rent': 8800,
                'gender_type': 'Girls',
                'available_beds': 3,
                'owner': owner2,
                'latitude': 23.0285,
                'longitude': 72.5150,
                'address': 'Shivranjani Cross Road, Satellite, Ahmedabad',
                'amenities': 'AC, WiFi, Breakfast & Dinner, Washing Machine, Warden',
                'description': 'Well-maintained girls accommodation right next to Shivranjani BRTS.',
                'image_choice': 'pg_room_1.svg',
            },
            {
                'name': 'Metro Comfort PG',
                'locality': 'Vastral',
                'monthly_rent': 4800,
                'gender_type': 'Any',
                'available_beds': 10,
                'owner': owner1,
                'latitude': 23.0016,
                'longitude': 72.6606,
                'address': 'Near Vastral Gam Metro Station, Ahmedabad',
                'amenities': 'WiFi, Meals, Metro Access, 24x7 Security',
                'description': 'Affordable student hostel just 3 minutes walk from Vastral Metro station.',
                'image_choice': 'pg_room_2.svg',
            },
            {
                'name': 'Sardar Patel Boys Hostel',
                'locality': 'Nikol',
                'monthly_rent': 5200,
                'gender_type': 'Boys',
                'available_beds': 7,
                'owner': owner1,
                'latitude': 23.0468,
                'longitude': 72.6661,
                'address': 'Nikol Naroda Road, Nikol, Ahmedabad',
                'amenities': 'WiFi, Gujarati Meals, Study Hall, Parking',
                'description': 'Quiet student hostel with dedicated reading room and healthy meals.',
                'image_choice': 'pg_room_3.svg',
            },
            {
                'name': 'Campus Edge Co-Living',
                'locality': 'Navrangpura',
                'monthly_rent': 12500,
                'gender_type': 'Any',
                'available_beds': 4,
                'owner': owner2,
                'latitude': 23.0410,
                'longitude': 72.5535,
                'address': 'CG Road Lane, Navrangpura, Ahmedabad',
                'amenities': 'High-Speed WiFi, AC, Attached Bathroom, Housekeeping, Gym Access',
                'description': 'Modern studio-style PG rooms ideal for final-year students and interns.',
                'image_choice': 'pg_room_4.svg',
            },
            {
                'name': 'Green Park Girls Hostel',
                'locality': 'Bopal',
                'monthly_rent': 7800,
                'gender_type': 'Girls',
                'available_beds': 5,
                'owner': owner2,
                'latitude': 23.0295,
                'longitude': 72.4712,
                'address': 'Ambli Bopal Road, Bopal, Ahmedabad',
                'amenities': 'WiFi, Meals, CCTV, Refrigerator, Induction Kitchen',
                'description': 'Friendly environment with shared kitchen and high security for female students.',
                'image_choice': 'pg_room_1.svg',
            },
            {
                'name': 'Heritage Youth PG',
                'locality': 'Maninagar',
                'monthly_rent': 6200,
                'gender_type': 'Girls',
                'available_beds': 3,
                'owner': owner2,
                'latitude': 22.9990,
                'longitude': 72.6085,
                'address': 'Rambaug Road, Maninagar, Ahmedabad',
                'amenities': 'WiFi, Meals, RO Water, Study Desk',
                'description': 'Comfortable rooms in central Maninagar near coaching classes.',
                'image_choice': 'pg_room_2.svg',
            },
            {
                'name': 'Vastral Scholar Nest',
                'locality': 'Vastral',
                'monthly_rent': 4500,
                'gender_type': 'Boys',
                'available_beds': 9,
                'owner': owner1,
                'latitude': 23.0052,
                'longitude': 72.6540,
                'address': 'Mahadev Nagar Tekra, Vastral, Ahmedabad',
                'amenities': 'WiFi, Tiffin, Cupboard, Laundry',
                'description': 'Very economical PG for engineering and BCA students on a tight budget.',
                'image_choice': 'pg_room_3.svg',
            },
            {
                'name': 'Nikol Prime Residency',
                'locality': 'Nikol',
                'monthly_rent': 6800,
                'gender_type': 'Any',
                'available_beds': 6,
                'owner': owner2,
                'latitude': 23.0495,
                'longitude': 72.6710,
                'address': 'Gangotri Circle, Nikol, Ahmedabad',
                'amenities': 'AC Option, WiFi, Meals, CCTV, Parking',
                'description': 'Newly built accommodation near Gangotri Circle with clean common dining.',
                'image_choice': 'pg_room_4.svg',
            },
        ]

        created_count = 0
        for item in sample_pgs:
            _, was_created = PG.objects.get_or_create(
                name=item['name'],
                locality=locality_map[item['locality']],
                defaults={
                    'monthly_rent': item['monthly_rent'],
                    'gender_type': item['gender_type'],
                    'available_beds': item['available_beds'],
                    'owner': item['owner'],
                    'latitude': item['latitude'],
                    'longitude': item['longitude'],
                    'address': item['address'],
                    'amenities': item['amenities'],
                    'description': item['description'],
                    'image_choice': item['image_choice'],
                }
            )
            if was_created:
                created_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Seed complete! {len(locality_names)} localities ready, {created_count} new PGs created.'
            )
        )
