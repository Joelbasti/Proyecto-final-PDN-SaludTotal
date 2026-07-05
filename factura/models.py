from django.db import models
from datetime import date
from medicamentos.models import Medicamento
from personas.models import Persona


class DatosCliente(models.Model):
    ruc = models.CharField(max_length=13, default='9999999999999')
    ci = models.CharField(max_length=10, default='9999999999')
    nombre_cliente = models.CharField(max_length=40, default='Consumidor Final')
    email_cliente = models.CharField(max_length=50, null=True, blank=True)
    telefono_cliente = models.CharField(max_length=10, null=True, blank=True)

    def __str__(self):
        identificador = self.ruc if self.ruc != "9999999999999" else self.ci
        return f'{self.nombre_cliente} ({identificador})'


class Factura(models.Model):
    num_factura = models.CharField(max_length=12, unique=True)
    fecha = models.DateField(default=date.today)
    cliente = models.ForeignKey(DatosCliente, on_delete=models.PROTECT, null=True, blank=True)

    pedido_origen = models.OneToOneField(
        'ventas.PedidoVenta',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='factura_emitida'
    )

    subtotal = models.DecimalField(max_digits=7, decimal_places=2)
    iva = models.DecimalField(max_digits=4, decimal_places=2, default=0.00)
    total = models.DecimalField(max_digits=8, decimal_places=2)

    emitida_por = models.ForeignKey(Persona, on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name='facturas_emitidas')

    def __str__(self):
        return f'Factura {self.num_factura} - Total: ${self.total}'


class DetalleFactura(models.Model):
    factura = models.ForeignKey(Factura, on_delete=models.CASCADE, related_name='detalles')
    medicamento = models.ForeignKey(Medicamento, on_delete=models.PROTECT)
    cantidad = models.IntegerField()
    precio_unitario = models.DecimalField(max_digits=7, decimal_places=2)

    def __str__(self):
        return f'{self.cantidad}x {self.medicamento.nombre} en Factura {self.factura.num_factura}'


class Revision(models.Model):
    # AJUSTE: La revisión ahora va amarrada al PedidoVenta, no a la Factura
    pedido = models.OneToOneField(
        'ventas.PedidoVenta',
        on_delete=models.CASCADE,
        related_name='revision'
    )

    ESTADO_CHOICES = [
        ('A', 'Aprobada'),
        ('P', 'Pendiente'),
        ('R', 'Rechazada'),
    ]
    # AJUSTE: El estado por defecto debe ser 'P' (Pendiente)
    estado = models.CharField(max_length=1, choices=ESTADO_CHOICES, default='P')
    aprobado_por = models.ForeignKey(Persona, on_delete=models.SET_NULL, null=True, blank=True,
                                     related_name='revisiones_efectuadas')

    @property
    def fecha(self):
        return self.pedido.fecha_creacion

    def __str__(self):
        return f'Revisión Pedido #{self.pedido.nro_pedido} - Estado: {self.get_estado_display()}'