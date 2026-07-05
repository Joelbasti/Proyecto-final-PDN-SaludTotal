from django.shortcuts import render
from medicamentos.models import Medicamento

def index_or_router(request):
    user = request.user

    # 1. Si el usuario YA inició sesión, le RENDERIZAMOS su interfaz directamente
    if user.is_authenticated:
        if user.groups.filter(name='supervisores').exists() or user.is_superuser:
            return render(request, 'webapp/menu_supervisor.html')

        elif user.groups.filter(name='cajeros').exists():
            return render(request, 'webapp/menu_cajero.html')

    # 2. Si NO está logueado (o no pertenece a los grupos anteriores), ve la presentación con los productos
    medicamentos = Medicamento.objects.all()
    return render(request, 'webapp/presentacion.html', {'medicamentos': medicamentos})