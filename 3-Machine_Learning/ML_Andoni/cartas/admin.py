from django.contrib import admin

from .models import Carta, Precio


class PrecioEnLinea(admin.TabularInline):
    """El historial de precios aparece dentro de la ficha de cada carta."""
    model = Precio
    extra = 0
    ordering = ['-fecha']
    fields = ['fecha', 'fuente', 'eur', 'eur_foil', 'usd']
    readonly_fields = fields


@admin.register(Carta)
class CartaAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'set_codigo', 'numero', 'rareza', 'idioma', 'actualizada']
    list_filter = ['rareza', 'idioma']
    search_fields = ['nombre', 'set_codigo']
    inlines = [PrecioEnLinea]


@admin.register(Precio)
class PrecioAdmin(admin.ModelAdmin):
    list_display = ['carta', 'fecha', 'fuente', 'eur', 'eur_foil']
    list_filter = ['fuente', 'fecha']
    search_fields = ['carta__nombre']
    raw_id_fields = ['carta']
# Register your models here.
