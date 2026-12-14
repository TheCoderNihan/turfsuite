from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator

from decimal import Decimal


class Turf( models.Model ):

    class SportType( models.TextChoices ):
        FOOTBALL = 'FOOTBALL', 'Football'
        CRICKET = 'CRICKET', 'Cricket'
        BOTH = 'BOTH', 'Football and Cricket'
        OTHER = 'OTHER', 'Other'

    class SurfaceType( models.TextChoices ):
        NATURAL_GRASS = 'NATURAL_GRASS', 'Natural Grass'
        ARTIFICIAL_TURF = 'ARTIFICIAL_TURF', 'Artificial Turf'
        CONCRETE = 'CONCRETE', 'Concrete'
        OTHER = 'OTHER', 'Other'

    class Status( models.TextChoices ):
        PENDING = 'PENDING', 'Pending Approval'
        APPROVED = 'APPROVED', 'Approved'
        REJECTED = 'REJECTED', 'Rejected'

    # ForeignKey — connecting the owner
    owner = models.ForeignKey(  # establishes a relationship between the custom User model and the Turf model
        settings.AUTH_USER_MODEL,
        on_delete= models.CASCADE,
        related_name= 'turfs'
    )

    # Database field(models) for Turf table
    name = models.CharField(max_length=150)

    description = models.TextField()

    address = models.TextField()

    city = models.CharField(max_length=100)

    district = models.CharField(max_length=100)

    state = models.CharField(max_length=100)

    pincode = models.CharField(max_length=10)

    sport_type = models.CharField(
        max_length=20,
        choices=SportType.choices
    )

    surface_type = models.CharField(
        max_length=20,
        choices=SurfaceType.choices
    )

    price_per_hour = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING  # the default choice is pending
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)


    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.name
