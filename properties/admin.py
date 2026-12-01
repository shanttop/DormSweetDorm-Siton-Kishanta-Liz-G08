from django.contrib import admin
from .models import Amenity, BoardingHouse, Room, RoomPhoto

admin.site.register(Amenity)
admin.site.register(BoardingHouse)
admin.site.register(Room)
admin.site.register(RoomPhoto)