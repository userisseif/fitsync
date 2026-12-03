from datetime import datetime, timedelta
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import connection, transaction, IntegrityError
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .forms import ClassSessionForm, BookingForm, CancelForm
from .models import Booking, ClassSession, Member, Room, Service


def is_manager(user):
    return user.is_authenticated and user.is_staff


def _sessions_with_counts(queryset):
    sessions = list(queryset.select_related('service__staff', 'room'))
    if not sessions:
        return sessions
    # The legacy booking table is related by the natural session fields.
    with connection.cursor() as cur:
        cur.execute('''
          SELECT service_id, room_id, booking_date, booking_time,
                 COUNT(*) FILTER (WHERE status <> 'Cancelled')
          FROM booking GROUP BY service_id, room_id, booking_date, booking_time
        ''')
        counts = {(s, r, d, t): n for s, r, d, t, n in cur.fetchall()}
    for item in sessions:
        item.enrolled = counts.get((item.service_id, item.room_id, item.session_date, item.start_time), 0)
        item.spots = max(item.room.capacity - item.enrolled, 0)
    return sessions


def home(request):
    sessions = _sessions_with_counts(ClassSession.objects.order_by('-session_date', '-start_time')[:6])
    return render(request, 'schedule/home.html', {'sessions': sessions,
        'services': Service.objects.count(), 'members': Member.objects.count(),
        'bookings': Booking.objects.count()})


def timetable(request):
    qs = ClassSession.objects.all()
    category = request.GET.get('category', '').strip()
    intensity = request.GET.get('intensity', '').strip()
    instructor = request.GET.get('instructor', '').strip()
    query = request.GET.get('q', '').strip()
    if category:
        qs = qs.filter(service__category=category)
    if intensity in ('Low', 'Med', 'High'):
        qs = qs.filter(service__intensity=intensity)
    if instructor:
        qs = qs.filter(service__staff_id=instructor)
    if query:
        qs = qs.filter(Q(service__service_name__icontains=query) | Q(service__category__icontains=query))
    context = {
        'sessions': _sessions_with_counts(qs.order_by('-session_date', 'start_time')),
        'categories': Service.objects.order_by('category').values_list('category', flat=True).distinct(),
        'instructors': Service.objects.select_related('staff').order_by('staff__staff_name').values('staff_id','staff__staff_name').distinct(),
        'chosen_category': category, 'chosen_instructor': instructor,
        'chosen_intensity': intensity, 'query': query,
    }
    return render(request, 'schedule/timetable.html', context)


def class_detail(request, session_id):
    session = get_object_or_404(ClassSession.objects.select_related('service__staff', 'room'), pk=session_id)
    session = _sessions_with_counts(ClassSession.objects.filter(pk=session_id))[0]
    attendees = []
    if is_manager(request.user):
        attendees = Booking.objects.select_related('member').filter(
            service_id=session.service_id, room_id=session.room_id,
            booking_date=session.session_date, booking_time=session.start_time,
        ).order_by('member__member_name')
    return render(request, 'schedule/detail.html', {'session': session, 'attendees': attendees,
        'session_member_options': Member.objects.all().order_by('member_name') if is_manager(request.user) else []})


@login_required
@user_passes_test(is_manager)
def create_class(request):
    form = ClassSessionForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        data = form.cleaned_data
        try:
            with transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute('SELECT room_id FROM room WHERE room_id=%s FOR UPDATE', [data['room'].pk])
                # Re-check after lock to avoid two managers scheduling the same room at once.
                form.full_clean()
                if form.errors:
                    return render(request, 'schedule/create.html', {'form': form})
                item = ClassSession.objects.create(service=data['service'], room=data['room'],
                    session_date=data['session_date'], start_time=data['start_time'])
            messages.success(request, 'Class scheduled successfully.')
            return redirect('class_detail', session_id=item.pk)
        except IntegrityError:
            form.add_error(None, 'That session already exists.')
    return render(request, 'schedule/create.html', {'form': form})


@login_required
@user_passes_test(is_manager)
@require_POST
def book_class(request):
    form = BookingForm(request.POST)
    if not form.is_valid():
        messages.error(request, 'Choose a valid member and class.')
        return redirect('timetable')
    session_id = form.cleaned_data['session_id']
    try:
        with transaction.atomic():
            session = ClassSession.objects.select_related('room').select_for_update().get(pk=session_id)
            member = form.cleaned_data['member']
            with connection.cursor() as cur:
                cur.execute('''
                  SELECT COUNT(*) FROM booking
                  WHERE service_id=%s AND room_id=%s AND booking_date=%s AND booking_time=%s
                  AND status <> 'Cancelled'
                ''', [session.service_id, session.room_id, session.session_date, session.start_time])
                count = cur.fetchone()[0]
                cur.execute('''
                  SELECT status FROM booking WHERE member_id=%s AND service_id=%s
                  AND booking_date=%s AND booking_time=%s FOR UPDATE
                ''', [member.pk, session.service_id, session.session_date, session.start_time])
                existing = cur.fetchone()
                if existing and existing[0] != 'Cancelled':
                    messages.warning(request, 'This member is already booked.')
                    return redirect('class_detail', session_id=session.pk)
                if count >= session.room.capacity:
                    messages.error(request, 'Class Full — no more spaces are available.')
                    return redirect('class_detail', session_id=session.pk)
                if existing:
                    cur.execute('''
                      UPDATE booking SET status='Confirmed', room_id=%s WHERE
                      member_id=%s AND service_id=%s AND booking_date=%s AND booking_time=%s
                    ''', [session.room_id, member.pk, session.service_id, session.session_date, session.start_time])
                else:
                    cur.execute('''
                      INSERT INTO booking (member_id, service_id, booking_date, booking_time, room_id, status)
                      VALUES (%s,%s,%s,%s,%s,'Confirmed')
                    ''', [member.pk, session.service_id, session.session_date, session.start_time, session.room_id])
        messages.success(request, 'Member booked successfully.')
    except (ClassSession.DoesNotExist, IntegrityError):
        messages.error(request, 'Booking could not be completed.')
    return redirect('class_detail', session_id=session_id)


@login_required
@user_passes_test(is_manager)
@require_POST
def cancel_booking(request):
    form = CancelForm(request.POST)
    if not form.is_valid():
        messages.error(request, 'Invalid cancellation request.')
        return redirect('timetable')
    session_id = form.cleaned_data['session_id']
    session = get_object_or_404(ClassSession, pk=session_id)
    with transaction.atomic():
        changed = Booking.objects.filter(member=form.cleaned_data['member'], service=session.service,
            booking_date=session.session_date, booking_time=session.start_time, room=session.room).exclude(
            status='Cancelled').update(status='Cancelled')
    messages.success(request, 'Booking cancelled.' if changed else 'No active booking found.')
    return redirect('class_detail', session_id=session.pk)


@login_required
@user_passes_test(is_manager)
def analytics(request):
    rows = list(Service.objects.annotate(
        active_bookings=Count('booking', filter=~Q(booking__status='Cancelled')),
    ).select_related('staff').order_by('-active_bookings', 'service_name'))
    most_bookings = rows[0].active_bookings if rows else 0
    for row in rows:
        row.is_most_popular = most_bookings > 0 and row.active_bookings == most_bookings
    return render(request, 'schedule/analytics.html', {
        'rows': rows, 'most_popular': [r for r in rows if r.is_most_popular],
        'most_bookings': most_bookings,
    })


@login_required
@user_passes_test(is_manager)
def booking_records(request):
    records = Booking.objects.select_related('member', 'service', 'room').order_by('-booking_date', '-booking_time', 'member__member_name')
    return render(request, 'schedule/booking_records.html', {'records': records})
