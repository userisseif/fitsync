from django.db import models

class Member(models.Model):
    member_id = models.CharField(max_length=5, primary_key=True)
    member_name = models.CharField(max_length=80)
    phone = models.CharField(max_length=20, unique=True)
    email = models.EmailField(max_length=100, unique=True)

    class Meta:
        managed = False
        db_table = 'member'

    def __str__(self):
        return self.member_name


class Staff(models.Model):
    staff_id = models.CharField(max_length=5, primary_key=True)
    staff_name = models.CharField(max_length=80)
    staff_role = models.CharField(max_length=50)
    specialty = models.CharField(max_length=100)

    class Meta:
        managed = False
        db_table = 'staff'

    def __str__(self):
        return self.staff_name


class Room(models.Model):
    room_id = models.CharField(max_length=5, primary_key=True)
    room_name = models.CharField(max_length=80)
    area = models.CharField(max_length=60)
    capacity = models.PositiveIntegerField()

    class Meta:
        managed = False
        db_table = 'room'

    def __str__(self):
        return self.room_name


class Service(models.Model):
    service_id = models.CharField(max_length=5, primary_key=True)
    service_name = models.CharField(max_length=100)
    category = models.CharField(max_length=40)
    intensity = models.CharField(max_length=4, choices=[('Low', 'Low'), ('Med', 'Med'), ('High', 'High')])
    duration_min = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=8, decimal_places=2)
    staff = models.ForeignKey(Staff, on_delete=models.PROTECT, db_column='staff_id', related_name='services')

    class Meta:
        managed = False
        db_table = 'service'

    def __str__(self):
        return self.service_name


class Booking(models.Model):
    pk = models.CompositePrimaryKey('member', 'service', 'booking_date', 'booking_time')
    member = models.ForeignKey(Member, on_delete=models.PROTECT, db_column='member_id')
    service = models.ForeignKey(Service, on_delete=models.PROTECT, db_column='service_id')
    booking_date = models.DateField()
    booking_time = models.TimeField()
    room = models.ForeignKey(Room, on_delete=models.PROTECT, db_column='room_id')
    status = models.CharField(max_length=20)

    class Meta:
        managed = False
        db_table = 'booking'


class ClassSession(models.Model):
    id = models.BigAutoField(primary_key=True)
    service = models.ForeignKey(Service, on_delete=models.PROTECT, db_column='service_id')
    room = models.ForeignKey(Room, on_delete=models.PROTECT, db_column='room_id')
    session_date = models.DateField()
    start_time = models.TimeField()

    class Meta:
        managed = False
        db_table = 'class_session'
        ordering = ['session_date', 'start_time']

    def __str__(self):
        return f'{self.service.service_name} - {self.session_date} {self.start_time}'
