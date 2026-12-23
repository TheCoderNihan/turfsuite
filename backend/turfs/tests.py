from django.contrib.auth import get_user_model
from django.urls import reverse  # Converts a URL pattern name into its actual URL path

from rest_framework import status  # Provides readable HTTP status code constants (200, 201, 403, 404, etc.)
from rest_framework.test import APITestCase  # DRF test class that provides self.client for API requests

from .models import Turf  # Import the Turf model from the current app


User = get_user_model()  # Reference the custom User model for creating test users


class TurfManagementTests( APITestCase ):

    def setUp(self):  # Runs automatically before each test method to prepare fresh test data

        # Create a customer.
        self.customer = User.objects.create_user(
            email='customer@test.com',
            password='TestPassword123!',
            role=User.Role.CUSTOMER
        )

        # Create two turf owners.
        self.owner = User.objects.create_user(
            email='owner@test.com',
            password='TestPassword123!',
            role=User.Role.TURF_OWNER
        )

        self.other_owner = User.objects.create_user(
            email='otherowner@test.com',
            password='TestPassword123!',
            role=User.Role.TURF_OWNER
        )

        # Create an administrator.
        self.admin = User.objects.create_user(
            email='admin@test.com',
            password='TestPassword123!',
            role=User.Role.ADMIN
        )

        # Create a turf owned by the first owner.
        self.turf = Turf.objects.create(
            owner=self.owner,
            name='Green Arena',
            description='A football turf.',
            address='Main Road',
            city='Kozhikode',
            district='Kozhikode',
            state='Kerala',
            pincode='673001',
            sport_type='FOOTBALL',
            surface_type='ARTIFICIAL_TURF',
            price_per_hour='1500.00',
            status=Turf.Status.APPROVED
        )

        # Create a pending turf.
        self.pending_turf = Turf.objects.create(
            owner=self.owner,
            name='New Sports Arena',
            description='A newly registered turf.',
            address='Beach Road',
            city='Kozhikode',
            district='Kozhikode',
            state='Kerala',
            pincode='673002',
            sport_type='CRICKET',
            surface_type='NATURAL_GRASS',
            price_per_hour='1000.00',
            status=Turf.Status.PENDING
        )

        self.list_url = reverse('turf-list-create')  # Resolve and store the list/create endpoint URL once


    def test_owner_can_create_turf(self):

        self.client.force_authenticate( user = self.owner )  # Authenticate requests as self.owner without needing a JWT token

        data = {
            'name': 'Champions Turf',
            'description': 'A new football turf.',
            'address': 'City Road',
            'city': 'Kannur',
            'district': 'Kannur',
            'state': 'Kerala',
            'pincode': '670001',
            'sport_type': 'FOOTBALL',
            'surface_type': 'ARTIFICIAL_TURF',
            'price_per_hour': '1200.00'
        }

        response = self.client.post(  # Send a POST request to create a new turf
            self.list_url,
            data,
            format='json'  # Send the payload as JSON
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)  # Verify HTTP 201 (Created) is returned

        self.assertEqual(
            Turf.objects.get(name='Champions Turf').owner,
            self.owner  # Confirm the created turf is assigned to the logged-in owner
        )

        self.assertEqual(
            Turf.objects.get(name='Champions Turf').status,
            Turf.Status.PENDING  # Confirm newly created turfs start with PENDING status
        )


    def test_customer_cannot_create_turf(self):

        self.client.force_authenticate( user = self.customer )  # Authenticate as a regular customer

        response = self.client.post(
            self.list_url,
            {},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)  # Verify HTTP 403 (Forbidden) because customers cannot create turfs


    def test_owner_can_only_see_own_turfs(self):

        self.client.force_authenticate( user = self.owner )

        response = self.client.get(self.list_url)  # Fetch the list of turfs visible to self.owner

        self.assertEqual(response.status_code, status.HTTP_200_OK)  # Verify HTTP 200 (OK)

        returned_ids = [item['id'] for item in response.data]  # Extract the list of turf IDs from the response

        self.assertIn(self.turf.id, returned_ids)  # Owner should see their approved turf
        self.assertIn(self.pending_turf.id, returned_ids)  # Owner should also see their own pending turf

        other_turf = Turf.objects.create(  # Create a turf belonging to a different owner
            owner=self.other_owner,
            name='Other Owner Turf',
            description='Another turf.',
            address='Test Road',
            city='Kannur',
            district='Kannur',
            state='Kerala',
            pincode='670002',
            sport_type='FOOTBALL',
            surface_type='ARTIFICIAL_TURF',
            price_per_hour='1000.00'
        )

        response = self.client.get(self.list_url)

        returned_ids = [item['id'] for item in response.data]

        self.assertNotIn(other_turf.id, returned_ids)  # Confirm the other owner's turf is not included


    def test_customer_can_only_see_approved_turfs(self):

        self.client.force_authenticate( user = self.customer )

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        returned_ids = [item['id'] for item in response.data]

        self.assertIn(self.turf.id, returned_ids)  # Customers can see approved turfs
        self.assertNotIn(self.pending_turf.id, returned_ids)  # Customers must not see pending turfs


    def test_owner_can_view_own_turf(self):

        self.client.force_authenticate( user = self.owner )

        url = reverse(
            'turf-detail',
            kwargs={'pk': self.turf.id}  # Pass the turf's primary key (id) into the detail URL
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)


    def test_owner_cannot_view_another_owners_turf(self):

        other_turf = Turf.objects.create(
            owner=self.other_owner,
            name='Other Owner Turf',
            description='Another turf.',
            address='Test Road',
            city='Kannur',
            district='Kannur',
            state='Kerala',
            pincode='670002',
            sport_type='FOOTBALL',
            surface_type='ARTIFICIAL_TURF',
            price_per_hour='1000.00'
        )

        self.client.force_authenticate( user = self.owner )

        url = reverse(
            'turf-detail',
            kwargs={'pk': other_turf.id}
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)  # Returns 404 because the queryset filters out other owners' turfs


    def test_customer_cannot_view_pending_turf(self):

        self.client.force_authenticate( user = self.customer )

        url = reverse(
            'turf-detail',
            kwargs={'pk': self.pending_turf.id}
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)  # Pending turfs are hidden from customers (404)


    def test_owner_cannot_update_another_owners_turf(self):

        other_turf = Turf.objects.create(
            owner=self.other_owner,
            name='Other Owner Turf',
            description='Another turf.',
            address='Test Road',
            city='Kannur',
            district='Kannur',
            state='Kerala',
            pincode='670002',
            sport_type='FOOTBALL',
            surface_type='ARTIFICIAL_TURF',
            price_per_hour='1000.00'
        )

        self.client.force_authenticate( user = self.owner )

        url = reverse(
            'turf-detail',
            kwargs={'pk': other_turf.id}
        )

        response = self.client.patch(  # Send a PATCH request for a partial update
            url,
            {'name': 'Modified Turf'},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)  # Owner cannot modify a turf they do not own


    def test_admin_can_view_pending_turf(self):

        self.client.force_authenticate( user = self.admin )  # Authenticate as an administrator

        url = reverse(
            'turf-detail',
            kwargs={'pk': self.pending_turf.id}
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)  # Admins can view pending turfs for review/approval


    def test_admin_can_approve_pending_turf(self):  # Admins can approve pending turfs

        self.client.force_authenticate(user=self.admin)  # Authenticates without generating and passing JWT tokens during automated tests

        url = reverse(
            'turf-approve',
            kwargs={'pk': self.pending_turf.id}
        )

        response = self.client.patch(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.pending_turf.refresh_from_db()  # reloads the object's latest values from the database

        self.assertEqual(
            self.pending_turf.status,
            Turf.Status.APPROVED
        )


    def test_admin_can_reject_pending_turf(self):  # Admins can reject pending turfs

        self.client.force_authenticate(user=self.admin)

        url = reverse(
            'turf-reject',
            kwargs={'pk': self.pending_turf.id}
        )

        response = self.client.patch(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.pending_turf.refresh_from_db()

        self.assertEqual(
            self.pending_turf.status,
            Turf.Status.REJECTED
        )


    def test_admin_cannot_approve_already_approved_turf(self):  # Admins cannot approve already approved turfs

        self.client.force_authenticate(user=self.admin)

        url = reverse(
            'turf-approve',
            kwargs={'pk': self.turf.id}
        )

        response = self.client.patch(url)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


    def test_admin_cannot_reject_already_rejected_turf(self):  # Admins cannot reject already rejected turfs

        rejected_turf = Turf.objects.create(
            owner=self.owner,
            name='Rejected Turf',
            description='A rejected turf.',
            address='Main Road',
            city='Kozhikode',
            district='Kozhikode',
            state='Kerala',
            pincode='673003',
            sport_type='FOOTBALL',
            surface_type='ARTIFICIAL_TURF',
            price_per_hour='1000.00',
            status=Turf.Status.REJECTED
        )

        self.client.force_authenticate(user=self.admin)

        url = reverse(
            'turf-reject',
            kwargs={'pk': rejected_turf.id}
        )

        response = self.client.patch(url)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


    def test_owner_cannot_approve_pending_turf(self):  # Owner cannot approve pending turfs

        self.client.force_authenticate(user=self.owner)

        url = reverse(
            'turf-approve',
            kwargs={'pk': self.pending_turf.id}
        )

        response = self.client.patch(url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)  # 403 FORBIDDEN


    def test_owner_cannot_reject_pending_turf(self):  # Owner cannot reject pending turfs

        self.client.force_authenticate(user=self.owner)

        url = reverse(
            'turf-reject',
            kwargs={'pk': self.pending_turf.id}
        )

        response = self.client.patch(url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


    def test_customer_cannot_approve_pending_turf(self):  # Customer cannot approve pending turfs

        self.client.force_authenticate(user=self.customer)

        url = reverse(
            'turf-approve',
            kwargs={'pk': self.pending_turf.id}
        )

        response = self.client.patch(url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


    def test_customer_cannot_reject_pending_turf(self):  # Customer cannot reject pending turfs

        self.client.force_authenticate(user=self.customer)

        url = reverse(
            'turf-reject',
            kwargs={'pk': self.pending_turf.id}
        )

        response = self.client.patch(url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
