from django import forms
from .models import BoardingHouse, Room

class BoardingHouseForm(forms.ModelForm):
    class Meta:
        model = BoardingHouse
        fields = ['house_name', 'address', 'barangay', 'latitude', 'longitude', 'walking_distance_km', 'curfew_time', 'house_rules']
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