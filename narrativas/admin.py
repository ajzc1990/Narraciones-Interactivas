# narrativas/admin.py

from django.contrib import admin
from .models import Scene, Option

# 1. Definir cómo se mostrarán las Opciones dentro de la Escena (Inline)
class OptionInline(admin.TabularInline):
    model = Option
    fk_name = 'current_scene'
    extra = 1

# 2. Registrar el modelo Scene y añadir el OptionInline
@admin.register(Scene)
class SceneAdmin(admin.ModelAdmin):
    list_display = ('title',)
    inlines = [OptionInline]