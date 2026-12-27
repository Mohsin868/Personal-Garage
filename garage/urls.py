
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('add/', views.add_car, name='add_car'),

    path('car/<int:car_id>/', views.car_detail, name='car_detail'),
    path('car/<int:car_id>/edit/', views.edit_car, name='edit_car'),
    path('car/<int:car_id>/delete/', views.delete_car, name='delete_car'),

    path(
        'car/<int:car_id>/maintenance/add/',
        views.add_maintenance,
        name='add_maintenance'
    ),
    path(
        'maintenance/<int:record_id>/edit/',
        views.edit_maintenance,
        name='edit_maintenance'
    ),
    path(
        'maintenance/<int:record_id>/delete/',
        views.delete_maintenance,
        name='delete_maintenance'
    ),
]
