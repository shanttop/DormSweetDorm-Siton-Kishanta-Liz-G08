from django.urls import path
from . import views

urlpatterns = [
    path('my-properties/', views.landlord_property_list, name='landlord_property_list'),
    path('add-house/', views.add_boarding_house, name='add_boarding_house'),
    path('house/<int:house_id>/rooms/', views.manage_house_rooms, name='manage_house_rooms'),
    path('house/<int:house_id>/add-room/', views.add_room, name='add_room'),
]