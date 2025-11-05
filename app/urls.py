from django.urls import path

from app.views import *

urlpatterns = [
    path('weather/', weather_view),
    path('user/', UserView.as_view()),
    path('user/<int:pk>/', UserView.as_view()),
    path('', index_view, name='index'),
]
