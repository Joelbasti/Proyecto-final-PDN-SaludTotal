from django.forms import modelform_factory
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import PedidoVenta, DetallePedido
from medicamentos.models import Medicamento


class PedidoVentaForm(modelform_factory(PedidoVenta, exclude=['estado', 'validado_por'])):
    pass



def es_supervisor(user):
    return user.is_superuser or user.groups.filter(name='supervisores').exists()


@login_required
def nuevaVenta(request):
    if request.method == 'POST':
        formaPedido = PedidoVentaForm(request.POST)

        if formaPedido.is_valid():
            pedido_guardado = formaPedido.save()
            medicamentos_ids = request.POST.getlist('medicamentos[]')
            cantidades = request.POST.getlist('cantidades[]')
            precios = request.POST.getlist('precios[]')

            for i in range(len(medicamentos_ids)):
                if medicamentos_ids[i]:
                    DetallePedido.objects.create(
                        pedido=pedido_guardado,
                        medicamento_id=int(medicamentos_ids[i]),
                        cantidad=int(cantidades[i]),
                        precio_historico=float(precios[i])
                    )

            messages.success(request, f"Pedido #{pedido_guardado.nro_pedido} registrado exitosamente.")
            return redirect('ventas_detallePedido', id=pedido_guardado.nro_pedido)

        medicamentos_disponibles = Medicamento.objects.all().order_by('nombre')
        return render(request, 'ventas/nuevo.html', {
            'formaPedido': formaPedido,
            'medicamentos_disponibles': medicamentos_disponibles
        })
    else:
        formaPedido = PedidoVentaForm()
        medicamentos_disponibles = Medicamento.objects.all().order_by('nombre')

        return render(request, 'ventas/nuevo.html', {
            'formaPedido': formaPedido,
            'medicamentos_disponibles': medicamentos_disponibles
        })


@login_required
def detallePedido(request, id):
    pedido = get_object_or_404(PedidoVenta, pk=id)

    items_con_subtotal = []
    for item in pedido.items.all():
        item.subtotal_calculado = item.cantidad * item.precio_historico
        items_con_subtotal.append(item)

    return render(request, 'ventas/detalle_pedido.html', {
        'pedido': pedido,
        'items': items_con_subtotal,
        'es_supervisor': es_supervisor(request.user),
    })


@login_required
def listaPedidos(request):
    criterio = request.GET.get('criterio', 'nro_pedido')
    query = request.GET.get('q', '').strip()

    pedidos = PedidoVenta.objects.all().order_by('-nro_pedido')

    if query:
        if criterio == 'nro_pedido':
            if query.isdigit():
                pedidos = pedidos.filter(nro_pedido=int(query))
            else:
                pedidos = pedidos.none()
        elif criterio == 'vendedor':
            pedidos = pedidos.filter(vendedor__nombre__icontains=query) | pedidos.filter(vendedor__apellido__icontains=query)
        elif criterio == 'estado':
            estado_map = {'pendiente': 'P', 'aprobado': 'A', 'cancelado': 'C'}
            estado_code = estado_map.get(query.lower())
            if estado_code:
                pedidos = pedidos.filter(estado=estado_code)
            else:
                pedidos = pedidos.none()

    return render(request, 'ventas/lista_pedidos.html', {
        'pedidos': pedidos,
        'criterio': criterio,
        'query': query,
    })