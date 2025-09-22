from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('export_excel/', views.export_excel, name='export_excel'),
]