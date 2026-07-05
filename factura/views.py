from decimal import Decimal
from django.forms import modelform_factory
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Factura, DetalleFactura, Revision, DatosCliente


class DatosClienteForm(modelform_factory(DatosCliente, exclude=[])):
    pass


class FacturaForm(modelform_factory(
    Factura,
    exclude=['subtotal', 'iva', 'total', 'cliente', 'pedido_origen', 'emitida_por']
)):
    pass


def detalleFactura(request, id):
    factura = get_object_or_404(Factura, pk=id)
    return render(request, 'factura/detalle.html', {'factura': factura})


def historialFacturas(request):
    criterio = request.GET.get('criterio', 'num_factura')
    query = request.GET.get('q', '').strip()

    facturas = Factura.objects.all().order_by('-id')

    if query:
        if criterio == 'num_factura':
            facturas = facturas.filter(num_factura__icontains=query)
        elif criterio == 'cliente':
            facturas = facturas.filter(cliente__nombre_cliente__icontains=query)
        elif criterio == 'identificacion':
            facturas = facturas.filter(cliente__ruc__icontains=query) | facturas.filter(cliente__ci__icontains=query)

    return render(request, 'factura/historial.html', {
        'facturas': facturas,
        'criterio': criterio,
        'query': query,
    })


def nuevaFacturaDesdePedido(request, pedido_id):
    from ventas.models import PedidoVenta

    # Buscamos usando nro_pedido para mantener la consistencia
    pedido = get_object_or_404(PedidoVenta, nro_pedido=pedido_id)

    # NUEVO: si el pedido ya tiene una factura emitida, no permitir generar otra
    if hasattr(pedido, 'factura_emitida') and pedido.factura_emitida is not None:
        messages.info(request, f"El pedido #{pedido.nro_pedido} ya fue facturado anteriormente.")
        return redirect('factura_detalleFactura', id=pedido.factura_emitida.id)

    if request.method == 'POST':
        formaCliente = DatosClienteForm(request.POST)
        formaFactura = FacturaForm(request.POST)

        if formaCliente.is_valid() and formaFactura.is_valid():
            # 1. Guardamos o asociamos los datos del cliente
            cliente = formaCliente.save()

            # 2. Instanciamos la factura sin guardarla aún en la BD para calcular los montos
            factura = formaFactura.save(commit=False)
            factura.cliente = cliente
            factura.pedido_origen = pedido

            if hasattr(request.user, 'perfil_persona'):
                factura.emitida_por = request.user.perfil_persona

            # 3. Calculamos los valores monetarios recorriendo los items del pedido de origen
            subtotal_calculado = sum(item.cantidad * item.precio_historico for item in pedido.items.all())
            iva_calculado = Decimal('0.00')
            total_calculado = subtotal_calculado + iva_calculado

            factura.subtotal = subtotal_calculado
            factura.iva = iva_calculado
            factura.total = total_calculado
            factura.save()

            # 4. Migramos los items del PedidoVenta hacia el DetalleFactura real
            for item in pedido.items.all():
                DetalleFactura.objects.create(
                    factura=factura,
                    medicamento=item.medicamento,
                    cantidad=item.cantidad,
                    precio_unitario=item.precio_historico
                )

            # 5. Actualizamos el estado del pedido de origen a 'Aprobado para Facturar' si hiciera falta
            pedido.estado = 'A'
            pedido.save()

            messages.success(request, f"Factura {factura.num_factura} emitida correctamente.")
            # CORREGIDO: Redirección sin namespace
            return redirect('factura_detalleFactura', id=factura.id)

        return render(request, 'factura/crear_factura.html',
                      {'formaCliente': formaCliente, 'formaFactura': formaFactura, 'pedido': pedido})
    else:
        formaCliente = DatosClienteForm()
        formaFactura = FacturaForm()
        return render(request, 'factura/crear_factura.html',
                      {'formaCliente': formaCliente, 'formaFactura': formaFactura, 'pedido': pedido})


# FUNCIÓN DE AUDITORÍA COMPLETAMENTE CORREGIDA Y ACOPLADA A TU DETALLE
def revisarPedidoReceta(request, pedido_id):
    from ventas.models import PedidoVenta

    # 0. CORRECCIÓN: Solo supervisores o superusuarios pueden aprobar/rechazar
    es_supervisor = request.user.is_superuser or request.user.groups.filter(name='supervisores').exists()
    if not es_supervisor:
        messages.error(request, "No tienes permiso para realizar esta acción.")
        return redirect('ventas_listaPedidos')

    # 1. CORRECCIÓN: Buscamos por nro_pedido en lugar de pk
    pedido = get_object_or_404(PedidoVenta, nro_pedido=pedido_id)

    revision, created = Revision.objects.get_or_create(pedido=pedido)

    if request.method == 'POST':
        # 2. CORRECCIÓN: Capturamos 'nuevo_estado' que es el name que viene de tu HTML
        nuevo_estado = request.POST.get('nuevo_estado')

        if nuevo_estado in ['A', 'R']:
            revision.estado = nuevo_estado
            if hasattr(request.user, 'perfil_persona'):
                revision.aprobado_por = request.user.perfil_persona
            revision.save()

            if nuevo_estado == 'A':
                pedido.estado = 'A'  # Aprobado para Facturar
                messages.success(request, f"El pedido #{pedido.nro_pedido} fue aprobado con éxito.")
            else:
                pedido.estado = 'C'  # Cancelado / Rechazado
                messages.warning(request, f"El pedido #{pedido.nro_pedido} ha sido rechazado.")
            pedido.save()

            # 3. CORRECCIÓN: Volvemos de forma limpia al historial unificado de ventas
            return redirect('ventas_listaPedidos')

    return render(request, 'factura/revisar_receta.html', {'revision': revision, 'pedido': pedido})