# To connect the registration view to an API URL

from django.urls import path  # path allows us to define URL patterns
from .views import (
    CustomerRegistrationView,
    TurfOwnerRegistrationView,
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
    )
]