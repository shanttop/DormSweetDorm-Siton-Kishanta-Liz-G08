from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator

class CustomUser(AbstractUser):
    # Role choices
    ROLE_CHOICES = (
        ('Student', 'Student'),
        ('Landlord', 'Landlord'),
        ('Admin', 'Admin'),
    )

    
    email = models.EmailField(unique=True, max_length=100)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='Student')
    phone = models.CharField(max_length=20, blank=True, null=True)

    # email for login instead of username
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'first_name', 'last_name']

    def __str__(self):
        return f"{self.email} ({self.role})"

    @property
    def is_student(self):
        return self.role == 'Student'

    @property
    def is_landlord(self):
        return self.role == 'Landlord'

    @property
    def is_admin(self):
        return self.role == 'Admin'


class StudentProfile(models.Model):
    """CIT-U student details (from SDD 4.2 / 4.4)"""
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, primary_key=True, related_name='student_profile')
    student_number = models.CharField(max_length=20, unique=True, blank=False, null=False)
    course = models.CharField(max_length=100, blank=True, null=True)
    year_level = models.PositiveSmallIntegerField(
        blank=True, null=True,
        choices=[(i, str(i)) for i in range(1, 7)]
    )

    def __str__(self):
        return f"{self.user.email} — Student Profile"


class LandlordProfile(models.Model):
    """Landlord business info & verification status (from SDD 4.2 / 4.4)"""
    VERIFICATION_CHOICES = (
        ('Pending', 'Pending'),
        ('Verified', 'Verified'),
        ('Rejected', 'Rejected'),
    )

    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, primary_key=True, related_name='landlord_profile')
    business_name = models.CharField(max_length=100, blank=True, null=True)
    verification_status = models.CharField(
        max_length=20, choices=VERIFICATION_CHOICES, default='Pending'
    )
    verified_by = models.ForeignKey(
        CustomUser, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='verified_landlords'
    )
    verified_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.user.email} — Landlord ({self.verification_status})"