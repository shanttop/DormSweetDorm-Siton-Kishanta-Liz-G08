from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import BoardingHouse, Room
from .forms import BoardingHouseForm, RoomForm

def is_landlord(user):
    return user.is_authenticated and user.role == 'Landlord'

@login_required
def landlord_property_list(request):
    if not is_landlord(request.user):
        return redirect('dashboard_redirect')
    houses = BoardingHouse.objects.filter(landlord=request.user.landlord_profile)
    return render(request, 'properties/landlord_property_list.html', {'houses': houses})

@login_required
def add_boarding_house(request):
    if not is_landlord(request.user):
        return redirect('dashboard_redirect')
    if request.method == 'POST':
        form = BoardingHouseForm(request.POST)
        if form.is_valid():
            house = form.save(commit=False)
            house.landlord = request.user.landlord_profile
            house.save()
            messages.success(request, 'Boarding House added successfully!')
            return redirect('landlord_property_list')
    else:
        form = BoardingHouseForm()
    return render(request, 'properties/add_boarding_house.html', {'form': form})

@login_required
def manage_house_rooms(request, house_id):
    if not is_landlord(request.user):
        return redirect('dashboard_redirect')
    house = get_object_or_404(BoardingHouse, id=house_id, landlord=request.user.landlord_profile)
    rooms = house.rooms.all()
    return render(request, 'properties/manage_house_rooms.html', {'house': house, 'rooms': rooms})

@login_required
def add_room(request, house_id):
    if not is_landlord(request.user):
        return redirect('dashboard_redirect')
    house = get_object_or_404(BoardingHouse, id=house_id, landlord=request.user.landlord_profile)
    if request.method == 'POST':
        form = RoomForm(request.POST)
        if form.is_valid():
            room = form.save(commit=False)
            room.house = house
            room.save()
            form.save_m2m()
            messages.success(request, 'Room added successfully!')
            return redirect('manage_house_rooms', house_id=house.id)
    else:
        form = RoomForm()
    return render(request, 'properties/add_room.html', {'form': form, 'house': house})