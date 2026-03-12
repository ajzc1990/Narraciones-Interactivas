# narrativas/urls.py

from django.urls import path
from . import views

app_name = 'narrativas'

urlpatterns = [
    # 1. Ruta para el inicio (sin ID: /narrativas/)
    path('narrativas', views.inicio_narracion, name='inicio'),
    
    # 2. Ruta para cualquier escena (con ID: /scene/2/)
    # Notar que la vista es la misma, pero ahora maneja el pk
    path('scene/<int:pk>/', views.inicio_narracion, name='scene_detail'), 

    # 3. Maneja la elección
    path('scene/<int:scene_id>/choice/<int:choice_id>/', views.choice, name='choice'),
]