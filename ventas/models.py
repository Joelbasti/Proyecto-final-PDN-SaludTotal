from django.db import models

# Create your models here.
from medicamentos.models import Medicamento
from personas.models import Persona


class PedidoVenta(models.Model):
    ESTADOS_PEDIDO = [
        ('P', 'Pendiente de Validación (Requiere Receta)'),
        ('A', 'Aprobado para Facturar'),
        ('C', 'Cancelado'),
    ]

    nro_pedido = models.AutoField(primary_key=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    estado = models.CharField(max_length=1, choices=ESTADOS_PEDIDO, default='P')

    vendedor = models.ForeignKey(Persona, on_delete=models.PROTECT, related_name='pedidos_atendidos')
    validado_por = models.ForeignKey(Persona, on_delete=models.SET_NULL, null=True, blank=True,
                                     related_name='pedidos_validados')

    def __str__(self):
        return f'Pedido #{self.nro_pedido} - Estado: {self.get_estado_display()}'


class DetallePedido(models.Model):
    pedido = models.ForeignKey(PedidoVenta, on_delete=models.CASCADE, related_name='items')
    medicamento = models.ForeignKey(Medicamento, on_delete=models.PROTECT)
    cantidad = models.IntegerField()
    precio_historico = models.DecimalField(max_digits=7, decimal_places=2)

    def __str__(self):
        return f'{self.cantidad}x {self.medicamento.nombre} en Pedido #{self.pedido.nro_pedido}'