from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse, HttpResponseBadRequest, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.urls import reverse # Necesario para generar URLs en Python
from home.models import Cuento, Palabra, Pictograma # Asumiendo que están aquí
from .models import SesionLectura, Sincronizacion
import json
import logging
from datetime import datetime, timezone 

logger = logging.getLogger(__name__)

# ====================================================================
# 1. VISTA DE INTERFAZ (GET /voz/iniciar/<id>/)
# ====================================================================

def iniciar_narracion(request, cuento_id):
    """ Muestra la interfaz de lectura y pasa la configuración dinámica a JS. """
    cuento = get_object_or_404(Cuento, pk=cuento_id)
    
    # Usamos cuento.id_cuento, asumiendo que esa es la PK correcta en tu modelo Cuento
    try:
        cuento_pk = cuento.id_cuento
    except AttributeError:
        # Fallback si el campo se llama 'id' (el predeterminado de Django)
        cuento_pk = cuento.pk
    
    # 1. Definir la configuración para JavaScript
    config_data = {
        'cuento_id': cuento_pk,
        # Generación de URLs dinámicas. 'reverse' convierte el nombre de la URL a la ruta real.
        'api_url': reverse('voz_pictogramas:buscar_pictograma', kwargs={'palabra_recibida': 'PALABRA_PLACEHOLDER'}),
        'finalizar_url': reverse('voz_pictogramas:finalizar_sesion'),
    }
    
    # 2. Crear el contexto completo, incluyendo la configuración JSON para inyección segura
    context = {
        'cuento': cuento,
        'config_json': json.dumps(config_data) 
    }

    # 3. Renderizar la plantilla con el contexto
    return render(request, 'voz_pictogramas/narracion_interactiva.html', context)

# ====================================================================
# 2. API DE BÚSQUEDA (GET /voz/buscar_pictograma/<palabra>/)
# ====================================================================

@csrf_exempt
def buscar_pictograma_api(request, palabra_recibida):
    """ API: Busca el Pictograma que está enlazado a la Palabra por su descripción. """
    if request.method == 'GET':
        try:
            # CORRECCIÓN DE BÚSQUEDA: Asumimos que el campo de texto es 'descripcion'
            # Buscamos el Pictograma directamente a través de la descripción de la Palabra
            pictograma_obj = Pictograma.objects.select_related('palabra').get(
                palabra__descripcion__iexact=palabra_recibida 
            )
            
            return JsonResponse({
                'encontrado': True,
                'url': pictograma_obj.imagen.url, 
                'palabra': pictograma_obj.palabra.descripcion
            })
            
        except Pictograma.DoesNotExist:
            # Se activa si no hay un Pictograma enlazado a esa descripción de palabra
            return JsonResponse({
                'encontrado': False,
                'error': 'Palabra no asociada a un pictograma o no existe.',
                'palabra_leida': palabra_recibida
            })
    return HttpResponseBadRequest("Método no permitido.")


# ====================================================================
# 3. API DE GUARDADO (POST /voz/finalizar_sesion/)
# ====================================================================

@csrf_exempt
@login_required
def finalizar_sesion(request):
    """ Recibe el archivo de audio y los datos JSON de sincronización para guardarlos. """
    if request.method != 'POST':
        return HttpResponseBadRequest(json.dumps({'error': 'Solo se permite el método POST'}), content_type="application/json")

    try:
        # 1. Recuperar datos del FormData (audio y metadatos)
        metadata_str = request.POST.get('metadata')
        audio_file = request.FILES.get('audio_file')
            
        if not metadata_str:
             return JsonResponse({'error': 'Faltan los metadatos de la sesión'}, status=400)
            
        data = json.loads(metadata_str)
        cuento_id = data.get('cuento_id')
        duracion_seg = data.get('duracion_seg', 0)
        sincronizacion_data = data.get('sincronizacion', [])

        if not cuento_id:
            return JsonResponse({'error': 'Falta el ID del cuento'}, status=400)

        cuento = get_object_or_404(Cuento, pk=cuento_id)
        
        # Inicia la transacción segura
        with transaction.atomic():
            # 2. Crear Sesión de Lectura
            sesion = SesionLectura.objects.create(
                user=request.user,
                cuento=cuento,
                duracion_seg=duracion_seg,
                audio_file=audio_file 
            )

            # 3. Guardar registros de Sincronización
            for registro in sincronizacion_data:
                palabra_texto = registro.get('palabra')
                tiempo_ms = registro.get('tiempo')
                exitoso = registro.get('exitoso', False)

                if palabra_texto and tiempo_ms is not None:
                    try:
                        # Buscar la palabra por su descripción (usamos el mismo campo de búsqueda)
                        palabra_obj = Palabra.objects.get(descripcion__iexact=palabra_texto) 
                        # Buscar el pictograma enlazado a esa palabra
                        pictograma_obj = Pictograma.objects.get(palabra=palabra_obj)
                        
                        Sincronizacion.objects.create(
                            sesion=sesion,
                            palabra=palabra_obj,
                            pictograma=pictograma_obj,
                            tiempo_ms=tiempo_ms,
                            reconocimiento_exitoso=exitoso
                        )
                    except Palabra.DoesNotExist:
                        logger.warning(f"Palabra de sincronización no encontrada: {palabra_texto}")
                        pass 

        # 4. Respuesta de éxito
        return JsonResponse({
            'status': 'success',
            'mensaje': 'Sesión y audio guardados exitosamente.',
            'sesion_id': sesion.id
        })

    except json.JSONDecodeError:
        return JsonResponse({'error': 'Formato JSON de metadatos inválido.'}, status=400)
    except Exception as e:
        logger.error(f"Error al guardar la sesión: {e}", exc_info=True)
        return JsonResponse({'error': f'Error interno del servidor: {str(e)}'}, status=500)