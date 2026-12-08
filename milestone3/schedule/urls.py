from django.urls import path
from . import views

urlpatterns = [
    path('timetable/', views.timetable, name='timetable'),
    path('classes/<int:session_id>/', views.class_detail, name='class_detail'),
    path('manager/create/', views.create_class, name='create_class'),
    path('manager/classes/<int:session_id>/edit/', views.edit_class, name='edit_class'),
    path('manager/classes/<int:session_id>/delete/', views.delete_class, name='delete_class'),
    path('manager/book/', views.book_class, name='book_class'),
    path('manager/cancel/', views.cancel_booking, name='cancel_booking'),
    path('manager/bookings/', views.booking_records, name='booking_records'),
    path('manager/analytics/', views.analytics, name='analytics'),
]
