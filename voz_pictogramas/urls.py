# voz_pictogramas/urls.py

from django.urls import path
from . import views

app_name = 'voz_pictogramas'

urlpatterns = [
    # 1. URL para el inicio de la interfaz de narración
    path('iniciar/<int:cuento_id>/', views.iniciar_narracion, name='iniciar_narracion'),
    
    # 2. API para buscar el pictograma dado una palabra (Usado por JS)
    path('buscar_pictograma/<str:palabra_recibida>/', views.buscar_pictograma_api, name='buscar_pictograma'),
    
    # 3. API para finalizar y guardar la sesión
    path('finalizar_sesion/', views.finalizar_sesion, name='finalizar_sesion'),
]