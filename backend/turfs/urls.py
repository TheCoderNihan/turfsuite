from django.urls import path

from .views import (
    TurfListCreateView,
    TurfDetailView
)

urlpatterns = [
    path('', TurfListCreateView.as_view(), name = 'turf-list-create'),  # This handles listing and creating turfs
    path('<int:pk>/', TurfDetailView.as_view(), name = 'turf-detail'),
]