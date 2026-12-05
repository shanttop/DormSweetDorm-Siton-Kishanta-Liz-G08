from django import forms
from .models import BoardingHouse, Room, RoomPhoto, Amenity

class BoardingHouseForm(forms.ModelForm):
    class Meta:
        model = BoardingHouse
        fields = ['house_name', 'address', 'barangay', 'latitude', 'longitude', 'walking_distance_km', 'curfew_time', 'house_rules', 'cover_photo']
        widgets = {
            'curfew_time': forms.TimeInput(attrs={'type': 'time'}),
            'house_rules': forms.Textarea(attrs={'rows': 3}),
        }

class RoomForm(forms.ModelForm):
    class Meta:
        model = Room
        fields = ['room_name', 'monthly_price', 'capacity', 'description', 'amenities']
        widgets = {
            'amenities': forms.CheckboxSelectMultiple(),
        }

class MultipleFileInput(forms.FileInput):
    allow_multiple_selected = True

class MultipleFileField(forms.FileField):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleFileInput())
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        single_file_clean = super().clean
        if isinstance(data, (list, tuple)):
            result = [single_file_clean(d, initial) for d in data]
        else:
            result = single_file_clean(data, initial)
        return result

class RoomPhotoForm(forms.Form):
    images = MultipleFileField(
        widget=MultipleFileInput(attrs={'multiple': True, 'accept': 'image/*'}),
        required=False,
        label="Upload Photos (Max 10)"
    )