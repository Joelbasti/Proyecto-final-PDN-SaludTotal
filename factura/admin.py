from django.contrib import admin

# Register your models here.
from .models import DatosCliente, Factura, DetalleFactura, Revision

admin.site.register(DatosCliente)
admin.site.register(Factura)
admin.site.register(DetalleFactura)
admin.site.register(Revision)