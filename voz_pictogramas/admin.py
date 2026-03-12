# voz_pictogramas/admin.py

from django.contrib import admin
from .models import SesionLectura, Sincronizacion

class SincronizacionInline(admin.TabularInline):
    model = Sincronizacion
    extra = 0
    readonly_fields = ('palabra', 'pictograma', 'tiempo_ms', 'reconocimiento_exitoso')

@admin.register(SesionLectura)
class SesionLecturaAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'cuento', 'fecha_inicio', 'duracion_seg')
    list_filter = ('fecha_inicio', 'cuento')
    inlines = [SincronizacionInline]