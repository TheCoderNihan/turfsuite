from rest_framework.views import APIView
from rest_framework.response import Response

# Factory to create requests; force_authenticate to manually log in usersicate
from rest_framework.test import APIRequestFactory, force_authenticate

from accounts.permissions import (  # for testing custom permission classes
    IsCustomer,
    IsTurfOwner,
    IsAdministrator,
    IsTurfOwnerOrAdmin,
)

from django.contrib.auth import get_user_model  # Helper to fetch the active User model defined in settings.py
from django.urls import reverse  # Converts a URL pattern name (e.g., 'customer-register') into its actual URL path

from rest_framework import status  # Provides readable HTTP status code constants (like 200, 201, 400, 401)
from rest_framework.test import APITestCase  # DRF test class that gives us self.client to simulate API requests

from rest_framework_simplejwt.tokens import RefreshToken  # Used to manually generate JWT access/refresh tokens in tests


User = get_user_model()  # Store the custom User model class so we can create and query users

class AuthenticationTests(APITestCase):  # Test suite for registration, login, profile, and logout endpoints

    def setUp(self):  # Runs automatically before every individual test method to set up fresh test data
        
        # Create a customer for testing.
        self.user = User.objects.create_user(  # Saves a test user in a temporary test database (hashed password)
            email='customer@example.com',
            password='TurfSuite!Pass2026',
            first_name='Rahul',
            last_name='K'
        )

    # --------------------------------
    # CUSTOMER REGISTRATION
    # --------------------------------

    def test_customer_registration(self):

        data = {
            'email': 'newcustomer@example.com',
            'password': 'TurfSuite!Pass2026',
            'password_confirm': 'TurfSuite!Pass2026',
            'first_name': 'New',
            'last_name': 'Customer',
        }

        response = self.client.post(  # Simulate an HTTP POST request using DRF's test client
            reverse('customer-register'),  # Look up the URL path for the 'customer-register' route
            data,
            format='json'
        )

        # This checks whether two values are equal; If the response is 201, the test passes. If it is 400 or 500, the test fails
        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED  # Verify HTTP 201 (Created) was returned
        )

        user = User.objects.get(email='newcustomer@example.com')  # Fetch the newly created user from the test database

        self.assertEqual(user.role, User.Role.CUSTOMER)  # Confirm the user was assigned the CUSTOMER role
        self.assertTrue(user.check_password('TurfSuite!Pass2026'))  # Verify the password was hashed and matches the raw password


    def test_customer_cannot_register_as_admin(self):

        data = {
            'email': 'fakeadmin@example.com',
            'password': 'TurfSuite!Pass2026',
            'password_confirm': 'TurfSuite!Pass2026',
            'role': 'ADMIN',  # Attempt to escalate privileges by sending 'ADMIN' in the request
        }

        response = self.client.post(
            reverse('customer-register'),
            data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        user = User.objects.get(email='fakeadmin@example.com')

        self.assertEqual(user.role, User.Role.CUSTOMER)  # Confirm the backend ignored 'ADMIN' and forced CUSTOMER role


    def test_registration_password_mismatch(self):

        data = {
            'email': 'mismatch@example.com',
            'password': 'TurfSuite!Pass2026',
            'password_confirm': 'Different!Pass2026',  # Intentionally mismatched confirmation password
        }

        response = self.client.post(
            reverse('customer-register'),
            data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)  # Verify HTTP 400 (Bad Request) for validation error

    # --------------------------------
    # TURF OWNER REGISTRATION
    # --------------------------------

    def test_owner_registration(self):

        data = {
            'email': 'owner@example.com',
            'password': 'TurfSuite!Pass2026',
            'password_confirm': 'TurfSuite!Pass2026',
            'first_name': 'Turf',
            'last_name': 'Owner',
        }

        response = self.client.post(
            reverse('owner-register'),  # Use the turf owner registration route
            data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        user = User.objects.get(email='owner@example.com')

        self.assertEqual(user.role, User.Role.TURF_OWNER)  # Confirm the user received the TURF_OWNER role

    # --------------------------------
    # LOGIN
    # --------------------------------

    def test_login_with_correct_credentials(self):

        data = {
            'email': 'customer@example.com',  # Matches the user created in setUp()
            'password': 'TurfSuite!Pass2026',
        }

        response = self.client.post(
            reverse('token_obtain_pair'),  # SimpleJWT login endpoint that returns access & refresh tokens
            data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)  # Verify HTTP 200 (OK) on successful login

        self.assertIn('access', response.data)  # Check that an access token is in the JSON response
        self.assertIn('refresh', response.data)  # Check that a refresh token is in the JSON response


    def test_login_with_incorrect_password(self):

        data = {
            'email': 'customer@example.com',
            'password': 'WrongPassword123!',  # Wrong password to trigger failed authentication
        }

        response = self.client.post(
            reverse('token_obtain_pair'),
            data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)  # Verify HTTP 401 (Unauthorized) is returned

    # --------------------------------
    # USER PROFILE
    # --------------------------------

    def test_profile_requires_authentication(self):

        response = self.client.get(  # Send a GET request without any auth token
            reverse('user-profile')
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)  # Confirm unauthenticated users are blocked (401)


    def test_authenticated_user_can_view_profile(self):

        refresh = RefreshToken.for_user(self.user)  # Generate a valid JWT token pair for self.user without calling login

        self.client.credentials(  # Attach the Authorization header to all subsequent requests from self.client
            HTTP_AUTHORIZATION=f'Bearer {str(refresh.access_token)}'  # SimpleJWT expects 'Bearer <access_token>'
        )

        response = self.client.get(
            reverse('user-profile')
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['email'], self.user.email)  # Verify the returned profile belongs to self.user


    def test_user_can_update_profile(self):

        refresh = RefreshToken.for_user(self.user)

        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {str(refresh.access_token)}'
        )

        data = {
            'first_name': 'Updated Name',
            'phone_number': '9876543210',
        }

        response = self.client.patch(  # PATCH updates only the provided fields (partial update)
            reverse('user-profile'),
            data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.user.refresh_from_db()  # Reload self.user from the database to see the updated values

        self.assertEqual(self.user.first_name, 'Updated Name')
        self.assertEqual(self.user.phone_number, '9876543210')


    def test_user_cannot_change_own_role(self):

        refresh = RefreshToken.for_user(self.user)

        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {str(refresh.access_token)}'
        )

        response = self.client.patch(
            reverse('user-profile'),
            {'role': 'ADMIN'},  # Try to self-promote to ADMIN via profile update
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.user.refresh_from_db()  # Reload from DB to check if the role was actually modified

        self.assertEqual(self.user.role, User.Role.CUSTOMER)  # Confirm role stayed CUSTOMER (read-only/protected field)

    # --------------------------------
    # LOGOUT
    # --------------------------------

    def test_logout_blacklists_refresh_token(self):

        refresh = RefreshToken.for_user(self.user)

        access_token = str(refresh.access_token)  # Convert the access token object to a string for the header
        refresh_token = str(refresh)  # Convert the refresh token object to a string for the request body

        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {access_token}'
        )

        response = self.client.post(
            reverse('logout'),
            {'refresh': refresh_token},  # Send the refresh token so the logout view can blacklist it
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Attempt to reuse the blacklisted refresh token.
        response = self.client.post(
            reverse('token_refresh'),  # Endpoint that normally issues a new access token from a valid refresh token
            {'refresh': refresh_token},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)  # Confirm the blacklisted token is rejected (401)

class CustomerPermissionTestView(APIView):

    permission_classes = [IsCustomer]
    def get(self, request):
        return Response({'message': 'Customer access granted.'})


class TurfOwnerPermissionTestView(APIView):

    permission_classes = [IsTurfOwner]
    def get(self, request):
        return Response({'message': 'Turf owner access granted.'})


class AdministratorPermissionTestView(APIView):

    permission_classes = [IsAdministrator]
    def get(self, request):
        return Response({'message': 'Administrator access granted.'})


class TurfOwnerOrAdminPermissionTestView(APIView):

    permission_classes = [IsTurfOwnerOrAdmin]
    def get(self, request):
        return Response({'message': 'Owner or administrator access granted.'})


class RolePermissionTests(APITestCase):

    def setUp(self):

        self.customer = User.objects.create_user(
            email='customer@test.com',
            password='TestPassword123!',
            role=User.Role.CUSTOMER
        )

        self.owner = User.objects.create_user(
            email='owner@test.com',
            password='TestPassword123!',
            role=User.Role.TURF_OWNER
        )

        self.admin = User.objects.create_user(
            email='admin@test.com',
            password='TestPassword123!',
            role=User.Role.ADMIN
        )

        self.factory = APIRequestFactory()  # Creates simulated HTTP requests


    def check_permission(self, view_class, user):

        request = self.factory.get('/permission-test/')

        # Allows us to simulate a request from a particular authenticated user without generating and passing JWT tokens
        force_authenticate(request, user=user)

        response = view_class.as_view()(request)  # Runs the actual DRF view, including its permission checks
        return response


    # IsCustomer tests

    def test_customer_permission(self):

        response = self.check_permission(
            CustomerPermissionTestView,
            self.customer
        )

        self.assertEqual(response.status_code, 200)  # assertEqual() checks whether both values are equal. If the response is 200, the test passes; else fails


    def test_non_customer_denied(self):

        for user in [self.owner, self.admin]:

            response = self.check_permission(
                CustomerPermissionTestView,
                user
            )

            self.assertEqual(response.status_code, 403)


    # IsTurfOwner tests

    def test_turf_owner_permission(self):

        response = self.check_permission(
            TurfOwnerPermissionTestView,
            self.owner
        )

        self.assertEqual(response.status_code, 200)


    def test_non_owner_denied(self):

        for user in [self.customer, self.admin]:

            response = self.check_permission(
                TurfOwnerPermissionTestView,
                user
            )

            self.assertEqual(response.status_code, 403)


    # IsAdministrator tests

    def test_administrator_permission(self):

        response = self.check_permission(
            AdministratorPermissionTestView,
            self.admin
        )

        self.assertEqual(response.status_code, 200)


    def test_non_administrator_denied(self):

        for user in [self.customer, self.owner]:

            response = self.check_permission(
                AdministratorPermissionTestView,
                user
            )

            self.assertEqual(response.status_code, 403)


    # IsTurfOwnerOrAdmin tests

    def test_turf_owner_or_admin_permission(self):

        for user in [self.owner, self.admin]:

            response = self.check_permission(
                TurfOwnerOrAdminPermissionTestView,
                user
            )

            self.assertEqual(response.status_code, 200)


    def test_customer_denied_from_owner_or_admin_permission(self):

        response = self.check_permission(
            TurfOwnerOrAdminPermissionTestView,
            self.customer
        )

        self.assertEqual(response.status_code, 403)
