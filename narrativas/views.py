# narrativas/views.py

from django.shortcuts import render, get_object_or_404
from .models import Scene, Option
from django.http import Http404, HttpResponseRedirect
from django.urls import reverse

# MODIFICACIÓN CLAVE: Acepta 'pk' con valor por defecto None
def inicio_narracion(request, pk=None):
    """
    Muestra una escena específica (si se proporciona pk) o la escena inicial (pk=1).
    """
    if pk is None:
        # Si no se proporciona pk, intenta cargar la escena 1
        scene_id = 1
    else:
        # Si se proporciona pk, usa ese ID
        scene_id = pk
        
    try:
        # Busca la escena en la base de datos
        current_scene = Scene.objects.get(pk=scene_id)
    except Scene.DoesNotExist:
        # Error si la escena no existe
        raise Http404(f"La escena con ID {scene_id} no existe.") 
        
    return render(request, 'narrativas/scene.html', {'scene': current_scene})


# La vista 'choice' ya debería estar correcta
def choice(request, scene_id, choice_id):
    current_scene = get_object_or_404(Scene, pk=scene_id)
    choice_taken = get_object_or_404(Option, pk=choice_id, current_scene=current_scene)

    next_scene = choice_taken.next_scene
    
    if next_scene:
        # Redirige a la URL de la siguiente escena
        return HttpResponseRedirect(reverse('narrativas:scene_detail', args=[next_scene.id]))
    else:
        # Opción final (necesitas crear end_story.html)
        return render(request, 'narrativas/end_story.html', {'message': "Fin de la historia."})