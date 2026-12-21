from django.urls import path

from .views import result_view, upload_view

urlpatterns = [
    path('', upload_view, name='upload'),
    path('result/<int:pk>/', result_view, name='result'),
]
