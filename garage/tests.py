
from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse

from .models import Car, MaintenanceRecord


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
                'current_odometer': 50000,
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
                'current_odometer': 50000,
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
                'current_odometer': 50000,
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
                'current_odometer': 50000,
            }
        )

        self.assertRedirects(response, reverse('home'))

        self.assertEqual(
            Car.objects.filter(registration='ABC-123').count(),
            2
        )


class MaintenanceRecordTests(TestCase):

    def setUp(self):
        self.user1 = User.objects.create_user(
            username='maintenance_user',
            password='TestPassword123!'
        )

        self.user2 = User.objects.create_user(
            username='other_user',
            password='TestPassword123!'
        )

        self.car1 = Car.objects.create(
            owner=self.user1,
            name='Honda City',
            model_year=2021,
            engine='1.5L',
            registration='MAINT-123'
        )

        self.car2 = Car.objects.create(
            owner=self.user2,
            name='Toyota Yaris',
            model_year=2022,
            engine='1.3L',
            registration='OTHER-456'
        )

        self.record1 = MaintenanceRecord.objects.create(
            car=self.car1,
            service_type='oil_change',
            description='Engine oil and oil filter replaced.',
            service_date='2026-12-20',
            odometer=50000,
            cost=6500,
            workshop='City Auto Workshop',
            next_service_date='2027-06-20',
            next_service_mileage=55000
        )

        self.record2 = MaintenanceRecord.objects.create(
            car=self.car2,
            service_type='general_service',
            description='General vehicle inspection.',
            service_date='2026-12-20',
            odometer=30000,
            cost=4000,
            workshop='Other Workshop'
        )

        self.client.login(
            username='maintenance_user',
            password='TestPassword123!'
        )

    def test_maintenance_add_requires_login(self):
        self.client.logout()

        response = self.client.get(
            reverse('add_maintenance', args=[self.car1.id])
        )

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(
            response,
            f"{reverse('login')}?next={reverse('add_maintenance', args=[self.car1.id])}"
        )

    def test_user_can_add_maintenance_record(self):
        response = self.client.post(
            reverse('add_maintenance', args=[self.car1.id]),
            {
                'service_type': 'oil_change',
                'description': 'Oil and filter replaced.',
                'service_date': '2026-12-20',
                'odometer': 52000,
                'cost': '7000.00',
                'workshop': 'My Workshop',
                'next_service_date': '2027-06-20',
                'next_service_mileage': 57000,
            }
        )

        self.assertRedirects(
            response,
            reverse('car_detail', args=[self.car1.id])
        )

        new_record = MaintenanceRecord.objects.get(
            description='Oil and filter replaced.'
        )

        self.assertEqual(new_record.car, self.car1)

    def test_user_can_edit_own_maintenance_record(self):
        response = self.client.post(
            reverse('edit_maintenance', args=[self.record1.id]),
            {
                'service_type': 'oil_change',
                'description': 'Updated oil change record.',
                'service_date': '2026-12-20',
                'odometer': 51000,
                'cost': '7500.00',
                'workshop': 'Updated Workshop',
                'next_service_date': '2027-06-20',
                'next_service_mileage': 56000,
            }
        )

        self.assertRedirects(
            response,
            reverse('car_detail', args=[self.car1.id])
        )

        self.record1.refresh_from_db()

        self.assertEqual(
            self.record1.description,
            'Updated oil change record.'
        )

        self.assertEqual(self.record1.cost, 7500)

    def test_user_can_delete_own_maintenance_record(self):
        response = self.client.post(
            reverse('delete_maintenance', args=[self.record1.id])
        )

        self.assertRedirects(
            response,
            reverse('car_detail', args=[self.car1.id])
        )

        self.assertFalse(
            MaintenanceRecord.objects.filter(
                id=self.record1.id
            ).exists()
        )

    def test_user_cannot_edit_another_users_maintenance_record(self):
        response = self.client.get(
            reverse('edit_maintenance', args=[self.record2.id])
        )

        self.assertEqual(response.status_code, 404)

    def test_user_cannot_delete_another_users_maintenance_record(self):
        response = self.client.post(
            reverse('delete_maintenance', args=[self.record2.id])
        )

        self.assertEqual(response.status_code, 404)

        self.assertTrue(
            MaintenanceRecord.objects.filter(
                id=self.record2.id
            ).exists()
        )

    def test_future_service_date_is_rejected(self):
        response = self.client.post(
            reverse('add_maintenance', args=[self.car1.id]),
            {
                'service_type': 'oil_change',
                'description': 'Future service.',
                'service_date': '2099-01-01',
                'odometer': 52000,
                'cost': '5000.00',
                'workshop': 'Test Workshop',
                'next_service_date': '',
                'next_service_mileage': '',
            }
        )

        self.assertEqual(response.status_code, 200)

        self.assertFalse(
            MaintenanceRecord.objects.filter(
                description='Future service.'
            ).exists()
        )

    def test_next_service_mileage_must_be_greater_than_current(self):
        response = self.client.post(
            reverse('add_maintenance', args=[self.car1.id]),
            {
                'service_type': 'oil_change',
                'description': 'Invalid mileage test.',
                'service_date': '2026-12-20',
                'odometer': 50000,
                'cost': '5000.00',
                'workshop': 'Test Workshop',
                'next_service_date': '',
                'next_service_mileage': 49000,
            }
        )

        self.assertEqual(response.status_code, 200)

        self.assertFalse(
            MaintenanceRecord.objects.filter(
                description='Invalid mileage test.'
            ).exists()
        )

    def test_next_service_date_cannot_be_before_service_date(self):
        response = self.client.post(
            reverse('add_maintenance', args=[self.car1.id]),
            {
                'service_type': 'oil_change',
                'description': 'Invalid date test.',
                'service_date': '2026-12-20',
                'odometer': 50000,
                'cost': '5000.00',
                'workshop': 'Test Workshop',
                'next_service_date': '2026-12-19',
                'next_service_mileage': '',
            }
        )

        self.assertEqual(response.status_code, 200)

        self.assertFalse(
            MaintenanceRecord.objects.filter(
                description='Invalid date test.'
            ).exists()
        )



class OdometerSynchronizationTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='odometer_user',
            password='TestPassword123!'
        )

        self.car = Car.objects.create(
            owner=self.user,
            name='Toyota Yaris',
            model_year=2021,
            engine='1.0L',
            registration='ODO-123',
            current_odometer=0
        )

    def create_record(self, odometer):
        return MaintenanceRecord.objects.create(
            car=self.car,
            service_type='oil_change',
            description='Odometer synchronization test.',
            service_date='2026-12-20',
            odometer=odometer,
            cost=5000
        )

    def test_new_maintenance_record_updates_car_odometer(self):
        self.create_record(50000)

        self.car.refresh_from_db()

        self.assertEqual(self.car.current_odometer, 50000)

    def test_lower_maintenance_reading_does_not_reduce_odometer(self):
        self.car.current_odometer = 52000
        self.car.save()

        self.create_record(50000)

        self.car.refresh_from_db()

        self.assertEqual(self.car.current_odometer, 52000)

    def test_editing_record_to_higher_mileage_updates_odometer(self):
        record = self.create_record(50000)

        record.odometer = 53000
        record.save()

        self.car.refresh_from_db()

        self.assertEqual(self.car.current_odometer, 53000)

    def test_editing_old_record_to_lower_mileage_preserves_odometer(self):
        record = self.create_record(53000)

        record.odometer = 49000
        record.save()

        self.car.refresh_from_db()

        self.assertEqual(self.car.current_odometer, 53000)
