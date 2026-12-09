# StayFinder – PG & Hostel Finder

**Tagline:** *Find Your Perfect Stay, Feel at Home.*

StayFinder is a student-friendly Django web application built as a BCA college project. It helps college students find PG accommodations and hostels across Ahmedabad localities (Satellite, Bopal, Maninagar, Vastral, Nikol, Navrangpura) and allows PG owners to manage their listings and bookings.

---

## Key Features

- **Home Page**: Hero search, featured PGs, popular Ahmedabad localities, Why Choose StayFinder, How It Works, and newsletter signup.
- **PG Management (CRUD)**: Owners can Add, Edit, and Delete PGs; Tenants can view details.
- **Search & Filter**: Search by PG name, locality, gender (`Boys`, `Girls`, `Any`), min/max rent, available beds only, and sort by rent.
- **Nearby PG Search (Haversine)**: Calculates distance in km using latitude and longitude, with browser geolocation and Ahmedabad area presets.
- **Google Maps Embed**: Displays each PG on an embedded Google Map without needing an API key.
- **Authentication & Role Dashboards**: Signup/Login with `Owner` and `Tenant` roles & Django Groups/Permissions, plus separate Owner and Tenant dashboards.
- **Forms & Validation**: Custom validation for 10-digit Indian phone numbers (starting with 6-9), future visit dates, PG rent (₹1,500–₹40,000), and positive bed counts.
- **Booking System**: Reserve a bed with a ₹1,000 token, Stripe TEST MODE checkout (with safe Test Demo simulation fallback when Stripe keys are not set), automatic one-time bed deduction on success, and My Bookings history.
- **Forgot Password OTP**: 6-digit OTP sent via Django email (prints to terminal console when SMTP is not configured).
- **Optional Integrations**: Twilio SMS alerts and Google OAuth2 login (safely optional).
- **Admin Panel**: Customized `PGAdmin` (with `rent_band`) and `BookingAdmin`.

---

## Project Structure

```text
stayfinder_project/
    manage.py
    stayfinder_project/
        settings.py
        urls.py
        __init__.py
    listings/
        migrations/
        management/commands/seed_data.py
        templates/listings/
        static/listings/
            css/style.css
            js/main.js
            images/
        models.py
        views.py
        forms.py
        urls.py
        admin.py
    members/
        migrations/
        templates/members/
        models.py
        views.py
        forms.py
        urls.py
        admin.py
    requirements.txt
    .env.example
    .gitignore
    README.md
```

---

## Installation & Setup

### 1. Install Dependencies
```bash
cd stayfinder_project
pip install -r requirements.txt
```

### 2. Configure Environment Variables
Copy `.env.example` to `.env` and update values if needed:
```bash
copy .env.example .env
```

### 3. Database Setup (MySQL or SQLite)

#### Option A: Quick Start (SQLite)
By default (`USE_MYSQL=False`), Django uses SQLite (`db.sqlite3`) so you can run the project immediately without installing MySQL.

#### Option B: Switch to MySQL (`stayfinder_db`)
1. Open MySQL Command Line / phpMyAdmin / MySQL Workbench and create the database:
   ```sql
   CREATE DATABASE stayfinder_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```
2. Update your `.env` file:
   ```env
   USE_MYSQL=True
   DB_NAME=stayfinder_db
   DB_USER=root
   DB_PASSWORD=your_mysql_password
   DB_HOST=localhost
   DB_PORT=3306
   ```
3. Run migrations again (see step 4).

### 4. Run Migrations & Seed Sample Data
```bash
python manage.py makemigrations
python manage.py migrate
python manage.py seed_data
```

### 5. Create Admin Superuser
```bash
python manage.py createsuperuser
```

### 6. Run the Development Server
```bash
python manage.py runserver
```
Open in browser: `http://127.0.0.1:8000/`  
Admin panel: `http://127.0.0.1:8000/admin/`

---

## Demo Accounts (Created by `seed_data`)
- **Owner:** `rajesh_owner` / `owner12345`
- **Owner 2:** `meera_owner` / `owner12345`
- **Tenant:** `aarav_student` / `student12345`

---

## Deploying to PythonAnywhere
1. Push the project to GitHub (`.gitignore` excludes `.env`, `db.sqlite3`, and `staticfiles/`).
2. Clone the repository on PythonAnywhere and create a virtualenv.
3. Install `requirements.txt` and configure a MySQL database (`<username>$stayfinder_db`) in PythonAnywhere's Databases tab.
4. Set environment variables (`SECRET_KEY`, `USE_MYSQL=True`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`) in your WSGI file or `.env`.
5. Run `python manage.py migrate`, `python manage.py seed_data`, and `python manage.py collectstatic`.
6. Map `/static/` to `stayfinder_project/staticfiles` in the PythonAnywhere Web tab and reload.
