from django.urls import path
from . import views

urlpatterns = [
    path('my-properties/', views.landlord_property_list, name='landlord_property_list'),
    path('add-house/', views.add_boarding_house, name='add_boarding_house'),
    path('house/<int:house_id>/edit/', views.edit_boarding_house, name='edit_boarding_house'),
    path('house/<int:house_id>/delete/', views.delete_boarding_house, name='delete_boarding_house'),
    path('house/<int:house_id>/rooms/', views.manage_house_rooms, name='manage_house_rooms'),
    path('house/<int:house_id>/add-room/', views.add_room, name='add_room'),
    path('room/<int:room_id>/edit/', views.edit_room, name='edit_room'),
    path('room/<int:room_id>/delete/', views.delete_room, name='delete_room'),
    path('photo/<int:photo_id>/delete/', views.delete_room_photo, name='delete_room_photo'),
    path('search/', views.search_rooms, name='search_rooms'),
    path('room/<int:room_id>/details/', views.room_detail, name='room_detail'),
    path('room/<int:room_id>/reserve/', views.reserve_room, name='reserve_room'),
    path('my-reservations/', views.my_reservations, name='my_reservations'),
]