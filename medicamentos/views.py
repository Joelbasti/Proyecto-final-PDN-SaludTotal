from django.forms import modelform_factory
from django.shortcuts import render, redirect, get_object_or_404
from django import forms
from django.contrib import messages  # IMPORTACIÓN CORREGIDA
from medicamentos.models import Medicamento
from ventas.models import PedidoVenta  # IMPORTACIÓN CORREGIDA para acceder a los pedidos


# Formulario dinámico adaptado a tu modelo real con estilos Bootstrap automáticos
class MedicamentoForm(modelform_factory(Medicamento, exclude=[])):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if isinstance(field.widget, forms.Select):
                field.widget.attrs.update({'class': 'form-select'})
            else:
                field.widget.attrs.update({'class': 'form-control'})

    # Validaciones personalizadas basadas en tus campos de stock
    def clean(self):
        cleaned_data = super().clean()
        stock = cleaned_data.get('stock')
        stock_minimo = cleaned_data.get('stock_minimo')

        if stock is not None and stock_minimo is not None:
            if stock < stock_minimo:
                raise forms.ValidationError(
                    f'El stock inicial ({stock}) no puede ser menor al stock mínimo permitido ({stock_minimo}).'
                )
        return cleaned_data


def listaMedicamentos(request):
    query = request.GET.get('q', '').strip()
    medicamentos = Medicamento.objects.all()

    if query:
        if query.isdigit():
            medicamentos = medicamentos.filter(id=int(query))
        else:
            medicamentos = medicamentos.filter(nombre__icontains=query)

    return render(request, 'medicamentos/lista.html', {
        'medicamentos': medicamentos,
        'query': query,
    })


def detalleMedicamento(request, id):
    medicamento = get_object_or_404(Medicamento, pk=id)
    return render(request, 'medicamentos/detalle.html', {'medicamento': medicamento})


def nuevoMedicamento(request):
    if request.method == 'POST':
        formaMedicamento = MedicamentoForm(request.POST)
        if formaMedicamento.is_valid():
            formaMedicamento.save()
            return redirect('/medicamentos/')
        return render(request, 'medicamentos/nuevo.html', {'formaMedicamento': formaMedicamento})
    else:
        formaMedicamento = MedicamentoForm()
        return render(request, 'medicamentos/nuevo.html', {'formaMedicamento': formaMedicamento})


def editarMedicamento(request, id):
    medicamento = get_object_or_404(Medicamento, pk=id)
    if request.method == "POST":
        formaMedicamento = MedicamentoForm(request.POST, instance=medicamento)
        if formaMedicamento.is_valid():
            formaMedicamento.save()
            return redirect('/medicamentos/')
        return render(request, 'medicamentos/nuevo.html', {'formaMedicamento': formaMedicamento})
    else:
        formaMedicamento = MedicamentoForm(instance=medicamento)
        return render(request, 'medicamentos/nuevo.html', {'formaMedicamento': formaMedicamento})


def eliminarMedicamento(request, id):
    medicamento = get_object_or_404(Medicamento, pk=id)
    medicamento.delete()
    return redirect('/medicamentos/')


# FUNCIÓN DE AUDITORÍA COMPLETAMENTE PROCESADA Y REAL
def revisarPedidoReceta(request, pedido_id):
    if request.method == 'POST':
        # 1. Buscamos el objeto real en la base de datos usando el parámetro de la URL
        pedido = get_object_or_404(PedidoVenta, nro_pedido=pedido_id)

        # 2. Capturamos el nuevo estado enviado desde el formulario ('A' o 'R')
        nuevo_estado = request.POST.get('nuevo_estado')

        if nuevo_estado in ['A', 'R']:
            pedido.estado = nuevo_estado
            pedido.save()

            if nuevo_estado == 'A':
                messages.success(request, f"Pedido #{pedido.nro_pedido} aprobado de manera exitosa.")
            else:
                messages.warning(request, f"Pedido #{pedido.nro_pedido} ha sido rechazado de forma definitiva.")

    # 3. Redirección unificada para volver al historial general de ventas
    return redirect('ventas_listaPedidos')