# narrativas/models.py

from django.db import models

class Scene(models.Model):
    title = models.CharField(max_length=200) 
    text = models.TextField()
    
    def __str__(self):
        return self.title

class Option(models.Model):
    choice_text = models.CharField(max_length=150) # Hacemos este el primer campo de texto

    # Escena actual (no nula)
    current_scene = models.ForeignKey(
        Scene, 
        related_name='options', 
        on_delete=models.CASCADE
    )
    
    # Escena siguiente (nula para opciones finales)
    next_scene = models.ForeignKey(
        Scene, 
        related_name='incoming_options', 
        on_delete=models.SET_NULL, # Usamos SET_NULL para mayor seguridad
        null=True,                 # Permite nulos
        blank=True                 # Permite campos vacíos en el formulario
    )

    def __str__(self):
        # Asegúrate de que esto esté limpio y sin el '1' extra
        return f"{self.current_scene.title}: {self.choice_text}"