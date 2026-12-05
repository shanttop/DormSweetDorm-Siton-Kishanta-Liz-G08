from django.db import models
from accounts.models import LandlordProfile
from django.core.validators import MinValueValidator, MaxValueValidator

class Amenity(models.Model):
    amenity_name = models.CharField(max_length=50, unique=True)
    def __str__(self):
        return self.amenity_name

class BoardingHouse(models.Model):
    STATUS_CHOICES = (('Active', 'Active'), ('Archived', 'Archived'))
    
    landlord = models.ForeignKey(LandlordProfile, on_delete=models.CASCADE, related_name='boarding_houses')
    house_name = models.CharField(max_length=100)
    address = models.CharField(max_length=255)
    barangay = models.CharField(max_length=50)
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    walking_distance_km = models.DecimalField(max_digits=4, decimal_places=2, validators=[MinValueValidator(0), MaxValueValidator(3.00)])
    curfew_time = models.TimeField(null=True, blank=True)
    house_rules = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Active')
    created_at = models.DateTimeField(auto_now_add=True)
    cover_photo = models.ImageField(upload_to='house_photos/', blank=True, null=True)

    def __str__(self):
        return self.house_name

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.curfew_time:
            hour = self.curfew_time.hour
            if not (hour >= 20 or hour <= 2):
                raise ValidationError({'curfew_time': 'Curfew must be between 8:00 PM and 2:00 AM.'})

class Room(models.Model):
    STATUS_CHOICES = (('Available', 'Available'), ('Occupied', 'Occupied'), ('Archived', 'Archived'))
    
    house = models.ForeignKey(BoardingHouse, on_delete=models.CASCADE, related_name='rooms')
    room_name = models.CharField(max_length=50)
    monthly_price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(1), MaxValueValidator(50000)])
    capacity = models.PositiveIntegerField(validators=[MinValueValidator(1), MaxValueValidator(10)])
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='Available')
    description = models.TextField(blank=True, null=True)
    amenities = models.ManyToManyField(Amenity, blank=True)

    def __str__(self):
        return f"{self.house.house_name} - {self.room_name}"

class RoomPhoto(models.Model):
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='photos')
    image = models.ImageField(upload_to='room_photos/')
    is_cover = models.BooleanField(default=False)

    def __str__(self):
        return f"Photo for {self.room.room_name}"

# NEW MODEL: Reservation
class Reservation(models.Model):
    STATUS_CHOICES = (
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Declined', 'Declined'),
    )
    student = models.ForeignKey('accounts.CustomUser', on_delete=models.CASCADE)
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='reservations')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.email} - {self.room.room_name} ({self.status})"