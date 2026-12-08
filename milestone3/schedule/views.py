from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import IntegrityError, transaction
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .forms import ClassSessionForm, BookingForm, CancelForm
from .models import Booking, ClassSession, Member, Room, Service


def is_manager(user):
    return user.is_authenticated and user.is_staff


def add_booking_counts(sessions):
    for session in sessions:
        session.enrolled = Booking.objects.filter(
            service=session.service,
            room=session.room,
            booking_date=session.session_date,
            booking_time=session.start_time
        ).exclude(status='Cancelled').count()
        session.spots = max(0, session.room.capacity - session.enrolled)
    return sessions


def session_has_bookings(session):
    return Booking.objects.filter(
        service_id=session.service_id,
        room_id=session.room_id,
        booking_date=session.session_date,
        booking_time=session.start_time
    ).exists()


def home(request):
    sessions = ClassSession.objects.select_related('service__staff', 'room').order_by('-session_date', '-start_time')[:6]
    return render(request, 'schedule/home.html', {
        'sessions': add_booking_counts(sessions),
        'services': Service.objects.count(),
        'members': Member.objects.count(),
        'bookings': Booking.objects.count()
    })


def timetable(request):
    sessions = ClassSession.objects.select_related('service__staff', 'room').all()
    category = request.GET.get('category', '').strip()
    intensity = request.GET.get('intensity', '').strip()
    instructor = request.GET.get('instructor', '').strip()
    search = request.GET.get('q', '').strip()

    if category:
        sessions = sessions.filter(service__category=category)
    if intensity in ('Low', 'Med', 'High'):
        sessions = sessions.filter(service__intensity=intensity)
    if instructor:
        sessions = sessions.filter(service__staff_id=instructor)
    if search:
        sessions = sessions.filter(
            Q(service__service_name__icontains=search) |
            Q(service__category__icontains=search)
        )

    return render(request, 'schedule/timetable.html', {
        'sessions': add_booking_counts(sessions.order_by('-session_date', 'start_time')),
        'categories': Service.objects.order_by('category').values_list('category', flat=True).distinct(),
        'instructors': Service.objects.select_related('staff').order_by('staff__staff_name').values('staff_id', 'staff__staff_name').distinct(),
        'chosen_category': category,
        'chosen_intensity': intensity,
        'chosen_instructor': instructor,
        'query': search
    })


def class_detail(request, session_id):
    session = get_object_or_404(
        ClassSession.objects.select_related('service__staff', 'room'),
        pk=session_id
    )
    add_booking_counts([session])
    attendees = []
    members = []
    if is_manager(request.user):
        attendees = Booking.objects.select_related('member').filter(
            service=session.service,
            room=session.room,
            booking_date=session.session_date,
            booking_time=session.start_time
        ).order_by('member__member_name')
        members = Member.objects.order_by('member_name')

    return render(request, 'schedule/detail.html', {
        'session': session,
        'attendees': attendees,
        'session_member_options': members,
        'has_booking_history': session_has_bookings(session) if is_manager(request.user) else False
    })


@login_required
@user_passes_test(is_manager)
def create_class(request):
    form = ClassSessionForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        try:
            with transaction.atomic():
                Room.objects.select_for_update().get(pk=form.cleaned_data['room'].pk)
                form.full_clean()
                if form.errors:
                    return render(request, 'schedule/create.html', {'form': form})
                session = ClassSession.objects.create(
                    service=form.cleaned_data['service'],
                    room=form.cleaned_data['room'],
                    session_date=form.cleaned_data['session_date'],
                    start_time=form.cleaned_data['start_time']
                )
            messages.success(request, 'Class scheduled successfully.')
            return redirect('class_detail', session_id=session.pk)
        except IntegrityError:
            form.add_error(None, 'That session already exists.')
    return render(request, 'schedule/create.html', {'form': form})


@login_required
@user_passes_test(is_manager)
def edit_class(request, session_id):
    session = get_object_or_404(ClassSession, pk=session_id)
    if session_has_bookings(session):
        messages.error(request, 'This class has booking history and cannot be edited.')
        return redirect('class_detail', session_id=session_id)

    form = ClassSessionForm(request.POST or None, session=session)
    if request.method == 'POST' and form.is_valid():
        try:
            with transaction.atomic():
                session = ClassSession.objects.select_for_update().get(pk=session_id)
                if session_has_bookings(session):
                    messages.error(request, 'This class now has bookings and cannot be edited.')
                    return redirect('class_detail', session_id=session_id)
                Room.objects.select_for_update().get(pk=form.cleaned_data['room'].pk)
                form.full_clean()
                if form.errors:
                    return render(request, 'schedule/create.html', {
                        'form': form, 'editing': True, 'session': session
                    })
                session.service = form.cleaned_data['service']
                session.room = form.cleaned_data['room']
                session.session_date = form.cleaned_data['session_date']
                session.start_time = form.cleaned_data['start_time']
                session.save(update_fields=['service', 'room', 'session_date', 'start_time'])
            messages.success(request, 'Class updated successfully.')
            return redirect('class_detail', session_id=session_id)
        except (ClassSession.DoesNotExist, IntegrityError):
            form.add_error(None, 'Unable to update that session. Please try again.')
    return render(request, 'schedule/create.html', {
        'form': form, 'editing': True, 'session': session
    })


@login_required
@user_passes_test(is_manager)
def delete_class(request, session_id):
    session = get_object_or_404(ClassSession.objects.select_related('service', 'room'), pk=session_id)
    if request.method == 'POST':
        try:
            with transaction.atomic():
                session = ClassSession.objects.select_for_update().get(pk=session_id)
                if session_has_bookings(session):
                    messages.error(request, 'This class has booking history and cannot be deleted.')
                    return redirect('class_detail', session_id=session_id)
                session.delete()
            messages.success(request, 'Class deleted successfully.')
            return redirect('timetable')
        except ClassSession.DoesNotExist:
            messages.error(request, 'That class no longer exists.')
            return redirect('timetable')
        except IntegrityError:
            messages.error(request, 'This class cannot be deleted because it is in use.')
            return redirect('class_detail', session_id=session_id)
    return render(request, 'schedule/delete.html', {
        'session': session,
        'has_booking_history': session_has_bookings(session)
    })


@login_required
@user_passes_test(is_manager)
@require_POST
def book_class(request):
    form = BookingForm(request.POST)
    if not form.is_valid():
        messages.error(request, 'Choose a valid member and class.')
        return redirect('timetable')

    session_id = form.cleaned_data['session_id']
    member = form.cleaned_data['member']
    try:
        with transaction.atomic():
            session = ClassSession.objects.select_related('room').select_for_update().get(pk=session_id)
            booking = Booking.objects.filter(
                member=member,
                service=session.service,
                booking_date=session.session_date,
                booking_time=session.start_time
            ).first()

            if booking and booking.status != 'Cancelled':
                messages.warning(request, 'This member is already booked.')
                return redirect('class_detail', session_id=session_id)

            enrolled = Booking.objects.filter(
                service=session.service,
                room=session.room,
                booking_date=session.session_date,
                booking_time=session.start_time
            ).exclude(status='Cancelled').count()

            if enrolled >= session.room.capacity:
                messages.error(request, 'Class Full — no more spaces are available.')
                return redirect('class_detail', session_id=session_id)

            if booking:
                Booking.objects.filter(
                    member=member,
                    service=session.service,
                    booking_date=session.session_date,
                    booking_time=session.start_time
                ).update(status='Confirmed', room=session.room)
            else:
                Booking.objects.create(
                    member=member,
                    service=session.service,
                    booking_date=session.session_date,
                    booking_time=session.start_time,
                    room=session.room,
                    status='Confirmed'
                )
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

    session = get_object_or_404(ClassSession, pk=form.cleaned_data['session_id'])
    with transaction.atomic():
        bookings = Booking.objects.filter(
            member=form.cleaned_data['member'],
            service=session.service,
            room=session.room,
            booking_date=session.session_date,
            booking_time=session.start_time
        ).exclude(status='Cancelled')
        changed = bookings.update(status='Cancelled')

    messages.success(request, 'Booking cancelled.' if changed else 'No active booking found.')
    return redirect('class_detail', session_id=session.pk)


@login_required
@user_passes_test(is_manager)
def analytics(request):
    rows = list(Service.objects.annotate(
        active_bookings=Count('booking', filter=~Q(booking__status='Cancelled'))
    ).select_related('staff').order_by('-active_bookings', 'service_name'))
    most_bookings = rows[0].active_bookings if rows else 0
    for row in rows:
        row.is_most_popular = most_bookings > 0 and row.active_bookings == most_bookings
    return render(request, 'schedule/analytics.html', {
        'rows': rows,
        'most_popular': [row for row in rows if row.is_most_popular],
        'most_bookings': most_bookings
    })


@login_required
@user_passes_test(is_manager)
def booking_records(request):
    records = Booking.objects.select_related('member', 'service', 'room').order_by(
        '-booking_date', '-booking_time', 'member__member_name'
    )
    return render(request, 'schedule/booking_records.html', {'records': records})
