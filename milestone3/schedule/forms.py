from datetime import datetime, timedelta
from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone
from .models import ClassSession, Member, Room, Service

class BootstrapForm(forms.Form):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


class ClassSessionForm(BootstrapForm):
    service = forms.ModelChoiceField(queryset=Service.objects.all().order_by('service_name'))
    room = forms.ModelChoiceField(queryset=Room.objects.all().order_by('room_name'))
    session_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    start_time = forms.TimeField(widget=forms.TimeInput(attrs={'type': 'time'}))

    def clean(self):
        data = super().clean()
        service = data.get('service')
        room = data.get('room')
        day = data.get('session_date')
        start = data.get('start_time')
        if not all((service, room, day, start)):
            return data
        target_start = datetime.combine(day, start)
        target_end = target_start + timedelta(minutes=service.duration_min)
        other_sessions = ClassSession.objects.select_related('service').filter(session_date=day, room=room)
        for other in other_sessions:
            other_start = datetime.combine(day, other.start_time)
            other_end = other_start + timedelta(minutes=other.service.duration_min)
            if target_start < other_end and other_start < target_end:
                raise ValidationError('This room is already booked during that time.')
        return data


class BookingForm(BootstrapForm):
    member = forms.ModelChoiceField(queryset=Member.objects.all().order_by('member_name'))
    session_id = forms.IntegerField(widget=forms.HiddenInput())


class CancelForm(BootstrapForm):
    member = forms.ModelChoiceField(queryset=Member.objects.all().order_by('member_name'))
    session_id = forms.IntegerField(widget=forms.HiddenInput())
