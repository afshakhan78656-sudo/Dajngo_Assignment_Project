from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('pgs/', views.pg_list, name='pg_list'),
    path('pgs/nearby/', views.nearby_pgs, name='nearby_pgs'),
    path('pgs/add/', views.add_pg, name='add_pg'),
    path('pgs/<int:pk>/', views.pg_detail, name='pg_detail'),
    path('pgs/<int:pk>/edit/', views.edit_pg, name='edit_pg'),
    path('pgs/<int:pk>/delete/', views.delete_pg, name='delete_pg'),
    path('pgs/<int:pk>/reserve/', views.reserve_bed, name='reserve_bed'),
    path('bookings/<int:pk>/', views.booking_detail, name='booking_detail'),
    path('bookings/<int:pk>/pay/', views.pay_booking, name='pay_booking'),
    path('bookings/<int:pk>/success/', views.payment_success, name='payment_success'),
    path('bookings/<int:pk>/cancel/', views.payment_cancel, name='payment_cancel'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),
    path('localities/', views.locality_overview, name='locality_overview'),
    path('localities/add/', views.add_locality, name='add_locality'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('newsletter/subscribe/', views.subscribe_newsletter, name='subscribe_newsletter'),
]
