# voz_pictogramas/models.py
from django.db import models
from home.models import Cuento, Palabra, Pictograma # Asumimos que estos están en 'home'

class SesionLectura(models.Model):
    """Representa una sesión de lectura y grabación realizada por el usuario."""
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE)
    cuento = models.ForeignKey(Cuento, on_delete=models.SET_NULL, null=True, blank=True)
    fecha_inicio = models.DateTimeField(auto_now_add=True)
    duracion_seg = models.IntegerField(default=0)
    audio_file = models.FileField(upload_to='audios_grabados/', null=True, blank=True)
    
    def __str__(self):
        return f"Sesión {self.id} por {self.user.username}"

class Sincronizacion(models.Model):
    """Registra qué palabra se proyectó y en qué momento dentro de la sesión."""
    sesion = models.ForeignKey(SesionLectura, related_name='sincronizaciones', on_delete=models.CASCADE)
    palabra = models.ForeignKey(Palabra, on_delete=models.CASCADE)
    pictograma = models.ForeignKey(Pictograma, on_delete=models.CASCADE)
    tiempo_ms = models.IntegerField(help_text="Tiempo en milisegundos desde el inicio de la grabación.")
    reconocimiento_exitoso = models.BooleanField(default=True)
    
    def __str__(self):
        return f"{self.sesion.id} - {self.palabra.texto}"