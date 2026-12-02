from django.test import TestCase
from django.urls import reverse
from accounts.models import CustomUser, LandlordProfile
from properties.models import BoardingHouse, Room

class PropertyFeatureTests(TestCase):
    def setUp(self):
        # 1. Create a Landlord user
        self.landlord_user = CustomUser.objects.create_user(
            email='landlord@test.com', username='landlord', password='testpassword123', role='Landlord'
        )
        self.landlord_profile = LandlordProfile.objects.create(user=self.landlord_user)
        
        # 2. Create a Student user
        self.student_user = CustomUser.objects.create_user(
            email='student@test.com', username='student', password='testpassword123', role='Student'
        )
        
        # 3. Create a Boarding House
        self.house = BoardingHouse.objects.create(
            landlord=self.landlord_profile, house_name='Test House', address='123 St', 
            barangay='Lahug', latitude=10.0, longitude=10.0, walking_distance_km=1.0
        )

    # Test 1: Valid Input
    def test_valid_add_house(self):
        self.client.login(username='landlord@test.com', password='testpassword123')
        response = self.client.post(reverse('add_boarding_house'), {
            'house_name': 'New House', 'address': '456 St', 'barangay': 'IT Park',
            'latitude': 10.1, 'longitude': 10.1, 'walking_distance_km': 1.5
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(BoardingHouse.objects.filter(house_name='New House').exists())

    # Test 2: Invalid Input
    def test_invalid_add_room_price_zero(self):
        self.client.login(username='landlord@test.com', password='testpassword123')
        response = self.client.post(reverse('add_room', args=[self.house.id]), {
            'room_name': 'Bad Room', 'monthly_price': 0, 'capacity': 1
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Room.objects.filter(room_name='Bad Room').exists())

    # Test 3: Login Required (FIXED)
    def test_login_required_for_add_house(self):
        response = self.client.get(reverse('add_boarding_house'))
        self.assertEqual(response.status_code, 302) # Just check that it redirects
        self.assertIn('/login/', response.url) # Check that it redirects to login

    # Test 4: Blocked Access (FIXED)
    def test_student_cannot_add_house(self):
        self.client.login(username='student@test.com', password='testpassword123')
        response = self.client.get(reverse('add_boarding_house'))
        self.assertEqual(response.status_code, 302) # Just check that it redirects

    # Test 5: Cannot edit another user's record
    def test_landlord_cannot_edit_another_landlords_house(self):
        other_landlord = CustomUser.objects.create_user(email='other@test.com', username='other', password='pw', role='Landlord')
        LandlordProfile.objects.create(user=other_landlord)
        self.client.login(username='other@test.com', password='pw')
        response = self.client.get(reverse('edit_boarding_house', args=[self.house.id]))
        self.assertEqual(response.status_code, 404)

    # Test 6: Invalid ID returns 404
    def test_invalid_house_id_returns_404(self):
        self.client.login(username='landlord@test.com', password='testpassword123')
        response = self.client.get(reverse('manage_house_rooms', args=[9999]))
        self.assertEqual(response.status_code, 404)

    # Test 7: Custom 404 Page
    def test_custom_404_page(self):
        response = self.client.get('/this-page-does-not-exist/')
        self.assertEqual(response.status_code, 404)
        self.assertTemplateUsed(response, '404.html')

    # Test 8: Delete requires POST
    def test_delete_room_requires_post(self):
        self.client.login(username='landlord@test.com', password='testpassword123')
        room = Room.objects.create(house=self.house, room_name='To Delete', monthly_price=1000, capacity=1)
        response = self.client.get(reverse('delete_room', args=[room.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Room.objects.filter(id=room.id).exists())