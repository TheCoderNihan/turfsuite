from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserCreationForm

from .models import User

class CustomUserCreationForm (UserCreationForm):  # adapts Django's user creation form to our email-based model
    
    class Meta:
        model = User
        fields = ('email',)

@admin.register(User)  # registers custom User model with Django Admin
class CustomUserAdmin (UserAdmin):

    add_form = CustomUserCreationForm
    model =   User  # links the admin with the User model

    list_display = (  # determines which columns appear in the user list
        'email',
        'first_name',
        'last_name',
        'role',
        'phone_number',
        'is_staff',
        'is_active',
    )

    list_filter = (  # provides filters for roles and account permissions
        'role',
        'is_staff',
        'is_active',
    )

    search_fields = (  # allows administrators to search by email and name
        'email',
        'first_name',
        'last_name',
    )
    
    ordering = ('email',)

    fieldsets = (  # controls how an existing user's information is organized
        (None, {
            'fields': ('email', 'password')
        }),

        ('Personal Information', {
            'fields': (
                'first_name',
                'last_name',
                'phone_number',
                'role',
            )
        }),

        ('Permissions', {
            'fields': (
                'is_active',
                'is_staff',
                'is_superuser',
                'groups',
                'user_permissions',
            )
        }),

        ('Important Dates', {
            'fields': (
                'last_login',
                'date_joined',     
            )
        }),
    )

    add_fieldsets = (  # controls the fields shown when creating a user through Django Admin
        (None, {
            'classes': ('wide',),
            'fields': (
                'email',
                'password1',
                'password2',
                'role',
                'phone_number',
                'is_staff',
                'is_superuser',
            ),
        }),
    )