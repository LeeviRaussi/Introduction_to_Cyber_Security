from django.urls import path

from .views import homeView, membersView, registerView, addView, searchView

urlpatterns = [
    path('', homeView, name='home'),
    path('members/', membersView, name='members'),
    path('register/', registerView, name='register'),
    path('add/', addView, name='add'),
    path('search/', searchView, name='search')
]