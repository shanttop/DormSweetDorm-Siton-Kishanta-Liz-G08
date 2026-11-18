from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import get_user_model
from .models import StudentProfile, LandlordProfile

CustomUser = get_user_model()

class RegistrationForm(UserCreationForm):
    ROLE_CHOICES = [
        ('Student', 'Student'),
        ('Landlord', 'Landlord'),
    ]
    role = forms.ChoiceField(choices=ROLE_CHOICES, widget=forms.RadioSelect, initial='Student')
    phone = forms.CharField(max_length=20, required=False, label='Phone Number (optional)')

    # Student fields
    student_number = forms.CharField(max_length=20, required=False, label='CIT-U Student Number')
    course = forms.CharField(max_length=100, required=False, label='Course')
    year_level = forms.ChoiceField(
        choices=[('', '---------')] + [(str(i), str(i)) for i in range(1, 7)],
        required=False, label='Year Level'
    )

    # Landlord fields
    business_name = forms.CharField(max_length=100, required=False, label='Business / Boarding House Name')

    class Meta:
        model = CustomUser
        fields = [
            'email', 'username', 'first_name', 'last_name',
            'phone', 'role', 'password1', 'password2',
        ]

    def clean(self):
        cleaned_data = super().clean()
        role = cleaned_data.get('role')
        if role == 'Student':
            student_number = cleaned_data.get('student_number')
            if not student_number:
                self.add_error('student_number', 'Student number is required for Student accounts.')
            if student_number and StudentProfile.objects.filter(student_number=student_number).exists():
                self.add_error('student_number', 'This student number is already registered.')
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = self.cleaned_data['role']
        user.phone = self.cleaned_data.get('phone', '')
        if commit:
            user.save()
            if user.role == 'Student':
                StudentProfile.objects.create(
                    user=user,
                    student_number=self.cleaned_data['student_number'],
                    course=self.cleaned_data.get('course', ''),
                    year_level=self.cleaned_data.get('year_level') or None,
                )
            elif user.role == 'Landlord':
                LandlordProfile.objects.create(
                    user=user,
                    business_name=self.cleaned_data.get('business_name', ''),
                    verification_status='Pending',
                )
        return user

class CustomLoginForm(AuthenticationForm):
    username = forms.EmailField(
        label='Email address',
        widget=forms.EmailInput(attrs={'autofocus': True, 'class': 'form-control'})
    )
    password = forms.CharField(
        label='Password',
        strip=False,
        widget=forms.PasswordInput(attrs={'class': 'form-control'})
    )

class ProfileUpdateForm(forms.ModelForm):
    """Update basic user info + role-specific profile fields."""
    phone = forms.CharField(max_length=20, required=False, label='Phone Number')

    # Student 
    student_number = forms.CharField(max_length=20, required=False, label='Student Number')
    course = forms.CharField(max_length=100, required=False, label='Course')
    year_level = forms.ChoiceField(
        choices=[('', '---------')] + [(str(i), str(i)) for i in range(1, 7)],
        required=False, label='Year Level'
    )

    # Landlord 
    business_name = forms.CharField(max_length=100, required=False, label='Business Name')

    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'email']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        user = self.instance

        # role-specific fields
        if user.role == 'Student' and hasattr(user, 'student_profile'):
            self.fields['student_number'].initial = user.student_profile.student_number
            self.fields['course'].initial = user.student_profile.course
            self.fields['year_level'].initial = str(user.student_profile.year_level) if user.student_profile.year_level else ''
        elif user.role == 'Landlord' and hasattr(user, 'landlord_profile'):
            self.fields['business_name'].initial = user.landlord_profile.business_name

    def save(self, commit=True):
        user = super().save(commit=False)
        user.phone = self.cleaned_data.get('phone', '')

        if commit:
            user.save()

            if user.role == 'Student':
                profile, _ = StudentProfile.objects.get_or_create(user=user)
                profile.student_number = self.cleaned_data.get('student_number', profile.student_number)
                profile.course = self.cleaned_data.get('course', '')
                profile.year_level = self.cleaned_data.get('year_level') or None
                profile.save()

            elif user.role == 'Landlord':
                profile, _ = LandlordProfile.objects.get_or_create(user=user)
                profile.business_name = self.cleaned_data.get('business_name', '')
                profile.save()

        return user