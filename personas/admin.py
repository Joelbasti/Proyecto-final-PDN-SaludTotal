from django.contrib import admin

# Register your models here.
from .models import Domicilio, Telefono, Persona

admin.site.register(Domicilio)
admin.site.register(Telefono)
admin.site.register(Persona)