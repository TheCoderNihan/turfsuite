# To connect the registration view to an API URL

from django.urls import path  # path allows us to define URL patterns

from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from .views import (
    CustomerRegistrationView,
    TurfOwnerRegistrationView,
    UserProfileView,
    LogoutView,
)

urlpatterns = [  # list containing the URL patterns for this application
    path(
        'register/customer/',  # the URL path that we want to connect to our view 
        CustomerRegistrationView.as_view(),  # which view should handle requests to this URL
        name = 'customer-register'
    ),

    # Same logic as customer
    path(
        'register/owner/',
        TurfOwnerRegistrationView.as_view(),
        name = 'owner-register'
    ),

    # Login: Generates access and refresh tokens
    path(
        'login/',
        TokenObtainPairView.as_view(),  # imported
        name = 'token_obtain_pair'
    ),

    # Refresh: Generate a new access token
    path(
        'token/refresh/',
        TokenRefreshView.as_view(),  # imported
        name = 'token_refresh'
    ),

    path(
        'profile/',
        UserProfileView.as_view(),
        name = 'user-profile'
    ),

    path(
        'logout/',
        LogoutView.as_view(),
        name = 'logout'
    ),
]