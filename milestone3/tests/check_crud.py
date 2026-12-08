import os
import sys
from datetime import date, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ['DJANGO_SETTINGS_MODULE'] = 'tests.smoke_settings'
os.environ.setdefault('DATABASE_URL', 'postgresql://test:test@127.0.0.1:5432/test')
os.environ.setdefault('DJANGO_SECRET_KEY', 'test-key-local-only')

import django
django.setup()

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.db import connection
from django.test import Client
from schedule.models import Booking, ClassSession, Member, Room, Service, Staff

assert settings.DATABASES['default']['ENGINE'] == 'django.db.backends.sqlite3'
call_command('migrate', verbosity=0)
with connection.schema_editor() as editor:
    for model in (Member, Staff, Room, Service, ClassSession, Booking):
        editor.create_model(model)

Staff.objects.create(staff_id='T01', staff_name='Instructor One', staff_role='Trainer', specialty='Cardio')
Room.objects.create(room_id='R01', room_name='Studio One', area='Floor 1', capacity=5)
Room.objects.create(room_id='R02', room_name='Studio Two', area='Floor 2', capacity=5)
Service.objects.create(service_id='S01', service_name='HIIT', category='Fitness', intensity='High', duration_min=60, price=100, staff_id='T01')
Service.objects.create(service_id='S02', service_name='Yoga', category='Fitness', intensity='Low', duration_min=60, price=80, staff_id='T01')
Member.objects.create(member_id='M001', member_name='Member One', phone='01200000001', email='member@example.com')
first = ClassSession.objects.create(service_id='S01', room_id='R01', session_date=date(2027, 1, 4), start_time=time(10))
second = ClassSession.objects.create(service_id='S02', room_id='R01', session_date=date(2027, 1, 4), start_time=time(12))

client = Client(HTTP_HOST='localhost')
manager = get_user_model().objects.create_user(username='manager', password='testpassword', is_staff=True)
other = get_user_model().objects.create_user(username='member', password='testpassword')

edit_path = f'/manager/classes/{first.pk}/edit/'
delete_path = f'/manager/classes/{first.pk}/delete/'
assert client.get(edit_path).status_code == 302
assert client.post(delete_path).status_code == 302
client.force_login(other)
assert client.get(edit_path).status_code == 302
assert client.post(delete_path).status_code == 302
client.force_login(manager)

response = client.get(edit_path)
assert response.status_code == 200
assert b'2027-01-04' in response.content
assert b'Edit this' in response.content

invalid = client.post(edit_path, {'service': 'S01', 'room': 'R01', 'session_date': '2027-01-04', 'start_time': '12:30'})
assert invalid.status_code == 200
assert b'already booked during that time' in invalid.content
first.refresh_from_db()
assert first.start_time == time(10)

response = client.post(edit_path, {'service': 'S01', 'room': 'R02', 'session_date': '2027-01-05', 'start_time': '11:30'})
assert response.status_code == 302
first.refresh_from_db()
assert first.room_id == 'R02' and first.session_date == date(2027, 1, 5) and first.start_time == time(11, 30)

response = client.get(delete_path)
assert response.status_code == 200 and b'Yes, delete class' in response.content
csrf_client = Client(HTTP_HOST='localhost', enforce_csrf_checks=True)
csrf_client.force_login(manager)
assert csrf_client.post(delete_path).status_code == 403
assert ClassSession.objects.filter(pk=first.pk).exists()

response = client.post(delete_path)
assert response.status_code == 302
assert not ClassSession.objects.filter(pk=first.pk).exists()

Booking.objects.create(member_id='M001', service_id='S02', booking_date=date(2027, 1, 4), booking_time=time(12), room_id='R01', status='Confirmed')
second_edit = f'/manager/classes/{second.pk}/edit/'
second_delete = f'/manager/classes/{second.pk}/delete/'
assert client.get(second_edit).status_code == 302
assert client.post(second_edit, {'service': 'S02', 'room': 'R02', 'session_date': '2027-01-06', 'start_time': '14:00'}).status_code == 302
response = client.get(second_delete)
assert response.status_code == 200 and b'cannot be deleted' in response.content
assert client.post(second_delete).status_code == 302
assert ClassSession.objects.filter(pk=second.pk).exists()

Booking.objects.filter(member_id='M001').update(status='Cancelled')
assert client.get(second_edit).status_code == 302
assert client.post(second_delete).status_code == 302
assert ClassSession.objects.filter(pk=second.pk).exists()

new = client.post('/manager/create/', {'service': 'S02', 'room': 'R02', 'session_date': '2027-01-07', 'start_time': '15:00'})
assert new.status_code == 302
created = ClassSession.objects.get(service_id='S02', room_id='R02', session_date=date(2027, 1, 7))
assert client.get(f'/classes/{created.pk}/').status_code == 200
assert client.get('/timetable/').status_code == 200
assert client.get('/manager/analytics/').status_code == 200
print('PASS: CRUD create/read/edit/delete, overlaps, login protection, booking history and CSRF.')
print('Database used for these tests: temporary in-memory SQLite; live Supabase unchanged.')
