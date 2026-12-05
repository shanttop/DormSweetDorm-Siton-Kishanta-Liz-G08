from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import models, transaction
from .models import BoardingHouse, Room, Amenity, RoomPhoto, Reservation
from .forms import BoardingHouseForm, RoomForm, RoomPhotoForm

def is_landlord(user):
    return user.is_authenticated and user.role == 'Landlord'

# ==========================================
# LANDLORD VIEWS
# ==========================================

@login_required
def landlord_property_list(request):
    if not is_landlord(request.user):
        return redirect('dashboard_redirect')
    houses = BoardingHouse.objects.filter(landlord=request.user.landlord_profile).select_related('landlord__user')
    return render(request, 'properties/landlord_property_list.html', {'houses': houses})

@login_required
def add_boarding_house(request):
    if not is_landlord(request.user):
        return redirect('dashboard_redirect')
    if request.method == 'POST':
        form = BoardingHouseForm(request.POST, request.FILES)
        if form.is_valid():
            with transaction.atomic():
                house = form.save(commit=False)
                house.landlord = request.user.landlord_profile
                house.save()
            messages.success(request, 'Boarding House added successfully!')
            return redirect('landlord_property_list')
    else:
        form = BoardingHouseForm()
    return render(request, 'properties/add_boarding_house.html', {'form': form})

@login_required
def edit_boarding_house(request, house_id):
    if not is_landlord(request.user):
        return redirect('dashboard_redirect')
    house = get_object_or_404(BoardingHouse, id=house_id, landlord=request.user.landlord_profile)
    if request.method == 'POST':
        form = BoardingHouseForm(request.POST, request.FILES, instance=house)
        if form.is_valid():
            form.save()
            messages.success(request, 'Boarding House updated successfully!')
            return redirect('landlord_property_list')
    else:
        form = BoardingHouseForm(instance=house)
    return render(request, 'properties/edit_boarding_house.html', {'form': form, 'house': house})

@login_required
def delete_boarding_house(request, house_id):
    if not is_landlord(request.user):
        return redirect('dashboard_redirect')
    house = get_object_or_404(BoardingHouse, id=house_id, landlord=request.user.landlord_profile)
    if request.method == 'POST':
        house.delete()
        messages.success(request, 'Boarding House deleted successfully!')
        return redirect('landlord_property_list')
    return render(request, 'properties/delete_boarding_house.html', {'house': house})

@login_required
def manage_house_rooms(request, house_id):
    if not is_landlord(request.user):
        return redirect('dashboard_redirect')
    house = get_object_or_404(BoardingHouse, id=house_id, landlord=request.user.landlord_profile)
    rooms = house.rooms.prefetch_related('amenities', 'photos').all()
    return render(request, 'properties/manage_house_rooms.html', {'house': house, 'rooms': rooms})

@login_required
def add_room(request, house_id):
    if not is_landlord(request.user):
        return redirect('dashboard_redirect')
    house = get_object_or_404(BoardingHouse, id=house_id, landlord=request.user.landlord_profile)
    if request.method == 'POST':
        form = RoomForm(request.POST)
        photo_form = RoomPhotoForm(request.POST, request.FILES)
        if form.is_valid() and photo_form.is_valid():
            with transaction.atomic():
                room = form.save(commit=False)
                room.house = house
                room.save()
                form.save_m2m()
                
                images = photo_form.cleaned_data.get('images')
                if images:
                    for i, image in enumerate(images):
                        if i >= 10: break
                        RoomPhoto.objects.create(room=room, image=image, is_cover=(i == 0))
            messages.success(request, 'Room added successfully!')
            return redirect('manage_house_rooms', house_id=house.id)
    else:
        form = RoomForm()
        photo_form = RoomPhotoForm()
    return render(request, 'properties/add_room.html', {'form': form, 'photo_form': photo_form, 'house': house})

@login_required
def edit_room(request, room_id):
    if not is_landlord(request.user):
        return redirect('dashboard_redirect')
    room = get_object_or_404(Room, id=room_id, house__landlord=request.user.landlord_profile)
    if request.method == 'POST':
        form = RoomForm(request.POST, instance=room)
        photo_form = RoomPhotoForm(request.POST, request.FILES)
        if form.is_valid() and photo_form.is_valid():
            with transaction.atomic():
                form.save()
                images = photo_form.cleaned_data.get('images')
                if images:
                    existing_photos = room.photos.count()
                    for image in images:
                        if existing_photos >= 10: break
                        RoomPhoto.objects.create(room=room, image=image)
                        existing_photos += 1
            messages.success(request, 'Room updated successfully!')
            return redirect('manage_house_rooms', house_id=room.house.id)
    else:
        form = RoomForm(instance=room)
        photo_form = RoomPhotoForm()
    return render(request, 'properties/edit_room.html', {'form': form, 'photo_form': photo_form, 'room': room})

@login_required
def delete_room(request, room_id):
    if not is_landlord(request.user):
        return redirect('dashboard_redirect')
    room = get_object_or_404(Room, id=room_id, house__landlord=request.user.landlord_profile)
    if request.method == 'POST':
        house_id = room.house.id
        room.delete()
        messages.success(request, 'Room deleted successfully!')
        return redirect('manage_house_rooms', house_id=house_id)
    return render(request, 'properties/delete_room.html', {'room': room})

@login_required
def delete_room_photo(request, photo_id):
    if not is_landlord(request.user):
        return redirect('dashboard_redirect')
    photo = get_object_or_404(RoomPhoto, id=photo_id, room__house__landlord=request.user.landlord_profile)
    room_id = photo.room.id
    if request.method == 'POST':
        photo.delete()
        messages.success(request, 'Photo deleted successfully!')
        return redirect('edit_room', room_id=room_id)
    return render(request, 'properties/delete_room_photo.html', {'photo': photo})

# ==========================================
# STUDENT VIEWS
# ==========================================

@login_required
def search_rooms(request):
    if request.user.role != 'Student':
        return redirect('dashboard_redirect')
    rooms = Room.objects.filter(status='Available', house__status='Active').select_related('house').prefetch_related('photos', 'amenities')
    query = request.GET.get('q', '')
    barangay = request.GET.get('barangay', '')
    max_price = request.GET.get('max_price', '')
    amenity_ids = request.GET.getlist('amenities')
    if query:
        rooms = rooms.filter(models.Q(room_name__icontains=query) | models.Q(house__house_name__icontains=query))
    if barangay:
        rooms = rooms.filter(house__barangay__icontains=barangay)
    if max_price:
        rooms = rooms.filter(monthly_price__lte=max_price)
    if amenity_ids:
        for amenity_id in amenity_ids:
            rooms = rooms.filter(amenities__id=amenity_id)
    amenities = Amenity.objects.all()
    context = {
        'rooms': rooms, 'amenities': amenities, 'query': query,
        'barangay': barangay, 'max_price': max_price, 'selected_amenities': [int(a) for a in amenity_ids],
    }
    return render(request, 'properties/search_rooms.html', context)

@login_required
def room_detail(request, room_id):
    if request.user.role != 'Student':
        return redirect('dashboard_redirect')
    room = get_object_or_404(Room, id=room_id, status='Available', house__status='Active')
    return render(request, 'properties/room_detail.html', {'room': room})

@login_required
def reserve_room(request, room_id):
    if request.user.role != 'Student':
        return redirect('dashboard_redirect')
    
    room = get_object_or_404(Room, id=room_id, status='Available', house__status='Active')
    
    if request.method == 'POST':
        Reservation.objects.create(student=request.user, room=room)
        messages.success(request, f'Reservation request sent to the landlord for {room.room_name}!')
        return redirect('my_reservations')
    
    return render(request, 'properties/reserve_room.html', {'room': room})

@login_required
def my_reservations(request):
    if request.user.role != 'Student':
        return redirect('dashboard_redirect')
    reservations = Reservation.objects.filter(student=request.user).select_related('room', 'room__house')
    return render(request, 'properties/my_reservations.html', {'reservations': reservations})