from django.urls import path

from .views import (
    TurfListCreateView,
    TurfDetailView,
    TurfApprovalView,
    TurfRejectionView,
)

urlpatterns = [  # list containing the URL patterns for this application
    path('', TurfListCreateView.as_view(), name = 'turf-list-create'),  # This handles listing and creating turfs

    path('<int:pk>/', TurfDetailView.as_view(), name = 'turf-detail'),  # <int:pk> captures the turf ID from the URL and passes it to the view

    path(
        '<int:pk>/approve/',  # the URL path that we want to connect to our view
        TurfApprovalView.as_view(),  # which view should handle requests to this URL
        name = 'turf-approve'
    ),

    path(
        '<int:pk>/reject/',
        TurfRejectionView.as_view(),
        name = 'turf-reject'
    ),
]