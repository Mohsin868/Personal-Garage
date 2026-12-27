
from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse

from .models import Car


class GarageSecurityTests(TestCase):

    def setUp(self):
        self.user1 = User.objects.create_user(
            username='mohsin',
            password='TestPassword123!'
        )

        self.user2 = User.objects.create_user(
            username='garage_test',
            password='TestPassword123!'
        )

        self.car1 = Car.objects.create(
            owner=self.user1,
            name='Honda City',
            model_year=2021,
            engine='1.5L',
            registration='ABC-123'
        )

        self.car2 = Car.objects.create(
            owner=self.user2,
            name='Toyota Yaris',
            model_year=2022,
            engine='1.3L',
            registration='XYZ-456'
        )

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse('home'))

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(
            response,
            f"{reverse('login')}?next={reverse('home')}"
        )

    def test_user_only_sees_own_vehicles(self):
        self.client.login(
            username='mohsin',
            password='TestPassword123!'
        )

        response = self.client.get(reverse('home'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Honda City')
        self.assertNotContains(response, 'Toyota Yaris')

    def test_user_cannot_view_another_users_vehicle(self):
        self.client.login(
            username='mohsin',
            password='TestPassword123!'
        )

        response = self.client.get(
            reverse('car_detail', args=[self.car2.id])
        )

        self.assertEqual(response.status_code, 404)

    def test_user_cannot_edit_another_users_vehicle(self):
        self.client.login(
            username='mohsin',
            password='TestPassword123!'
        )

        response = self.client.get(
            reverse('edit_car', args=[self.car2.id])
        )

        self.assertEqual(response.status_code, 404)

    def test_user_cannot_delete_another_users_vehicle(self):
        self.client.login(
            username='mohsin',
            password='TestPassword123!'
        )

        response = self.client.post(
            reverse('delete_car', args=[self.car2.id])
        )

        self.assertEqual(response.status_code, 404)
        self.assertTrue(Car.objects.filter(id=self.car2.id).exists())

    def test_added_vehicle_is_assigned_to_logged_in_user(self):
        self.client.login(
            username='mohsin',
            password='TestPassword123!'
        )

        response = self.client.post(
            reverse('add_car'),
            {
                'name': 'Honda Civic',
                'model_year': 2023,
                'engine': '1.8L',
                'registration': 'DEF-789',
            }
        )

        self.assertRedirects(response, reverse('home'))

        new_car = Car.objects.get(name='Honda Civic')

        self.assertEqual(new_car.owner, self.user1)

    def test_user_can_edit_own_vehicle(self):
        self.client.login(
            username='mohsin',
            password='TestPassword123!'
        )

        response = self.client.post(
            reverse('edit_car', args=[self.car1.id]),
            {
                'name': 'Honda City Updated',
                'model_year': 2021,
                'engine': '1.5L',
                'registration': 'ABC-123',
            }
        )

        self.assertRedirects(
            response,
            reverse('car_detail', args=[self.car1.id])
        )

        self.car1.refresh_from_db()

        self.assertEqual(self.car1.name, 'Honda City Updated')

    def test_user_can_delete_own_vehicle(self):
        self.client.login(
            username='mohsin',
            password='TestPassword123!'
        )

        response = self.client.post(
            reverse('delete_car', args=[self.car1.id])
        )

        self.assertRedirects(response, reverse('home'))

        self.assertFalse(
            Car.objects.filter(id=self.car1.id).exists()
        )



class GarageValidationTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='validation_user',
            password='TestPassword123!'
        )

        self.client.login(
            username='validation_user',
            password='TestPassword123!'
        )

        self.car = Car.objects.create(
            owner=self.user,
            name='Honda City',
            model_year=2021,
            engine='1.5L',
            registration='ABC-123'
        )

    def test_vehicle_name_cannot_be_too_short(self):
        response = self.client.post(
            reverse('add_car'),
            {
                'name': 'A',
                'model_year': 2023,
                'engine': '1.5L',
                'registration': 'NEW-123',
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(Car.objects.filter(registration='NEW-123').exists())

    def test_model_year_cannot_be_in_the_future(self):
        response = self.client.post(
            reverse('add_car'),
            {
                'name': 'Honda Civic',
                'model_year': 9999,
                'engine': '1.8L',
                'registration': 'NEW-456',
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(Car.objects.filter(registration='NEW-456').exists())

    def test_duplicate_registration_is_rejected_for_same_user(self):
        response = self.client.post(
            reverse('add_car'),
            {
                'name': 'Toyota Corolla',
                'model_year': 2022,
                'engine': '1.6L',
                'registration': 'ABC-123',
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            Car.objects.filter(owner=self.user).count(),
            1
        )

    def test_same_registration_allowed_for_different_users(self):
        another_user = User.objects.create_user(
            username='another_user',
            password='TestPassword123!'
        )

        self.client.logout()
        self.client.login(
            username='another_user',
            password='TestPassword123!'
        )

        response = self.client.post(
            reverse('add_car'),
            {
                'name': 'Toyota Yaris',
                'model_year': 2022,
                'engine': '1.3L',
                'registration': 'ABC-123',
            }
        )

        self.assertRedirects(response, reverse('home'))

        self.assertEqual(
            Car.objects.filter(registration='ABC-123').count(),
            2
        )
