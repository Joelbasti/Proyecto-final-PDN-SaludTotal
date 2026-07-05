from django.forms import modelform_factory
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from openpyxl import Workbook
from django import forms
from django.db import models

from .models import Persona

# Formulario dinámico
class PersonaForm(modelform_factory(Persona, exclude=[])):
    def clean_edad(self):
        edad = self.cleaned_data.get('edad')
        if edad is not None and edad < 0:
            raise forms.ValidationError('La edad no puede ser un número negativo.')
        return edad

def listaPersonas(request):
    query = request.GET.get('q', '').strip()
    personas = Persona.objects.all()

    if query:
        if query.isdigit():
            personas = personas.filter(id=int(query))
        else:
            personas = personas.filter(
                models.Q(nombre__icontains=query) |
                models.Q(apellido__icontains=query) |
                models.Q(email__icontains=query)
            )

    return render(request, 'personas/lista.html', {
        'personas': personas,
        'query': query,
    })

def detallePersona(request, id):
    persona = get_object_or_404(Persona, pk=id)
    return render(request, 'personas/detalle.html', {'persona': persona})

def nuevaPersona(request):
    if request.method == 'POST':
        formaPersona = PersonaForm(request.POST)
        if formaPersona.is_valid():
            formaPersona.save()
            # CORRECCIÓN: Redirección por ruta absoluta del navegador
            return redirect('/personas/')
        return render(request, 'personas/nuevo.html', {'formaPersona': formaPersona})
    else:
        formaPersona = PersonaForm()
        return render(request, 'personas/nuevo.html', {'formaPersona': formaPersona})

def editarPersona(request, id):
    persona = get_object_or_404(Persona, pk=id)
    if request.method == "POST":
        formaPersona = PersonaForm(request.POST, instance=persona)
        if formaPersona.is_valid():
            formaPersona.save()
            # CORRECCIÓN: Redirección por ruta absoluta del navegador
            return redirect('/personas/')
        return render(request, 'personas/nuevo.html', {'formaPersona': formaPersona})
    else:
        formaPersona = PersonaForm(instance=persona)
        return render(request, 'personas/nuevo.html', {'formaPersona': formaPersona})

def eliminarPersona(request, id):
    persona = get_object_or_404(Persona, pk=id)
    persona.delete()
    # CORRECCIÓN: Redirección por ruta absoluta del navegador
    return redirect('/personas/')

def buscar_apellido(request, apellido):
    personas = Persona.objects.filter(apellido__icontains=apellido)
    if not personas.exists():
        mensaje = f"No se encontró ninguna persona con el apellido '{apellido}'"
        return render(request, 'personas/buscar.html', {'mensaje': mensaje})
    return render(request, 'personas/buscar.html', {'personas': personas})

def export_to_excel(request):
    data = Persona.objects.all().values_list('id', 'nombre', 'apellido', 'email')
    data_actualizada = []

    for row_data in data:
        nombre_completo = f'{row_data[1]} {row_data[2]}'
        data_actualizada.append((row_data[0], nombre_completo, row_data[3]))

    workbook = Workbook()
    sheet = workbook.active

    headers = ['id', 'Nombres', 'Email']
    for colum_num, header in enumerate(headers, 1):
        sheet.cell(row=1, column=colum_num, value=header)

    for row_num, row_data in enumerate(data_actualizada, 2):
        for col_num, cell_value in enumerate(row_data, 1):
            sheet.cell(row=row_num, column=col_num, value=cell_value)

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename=tabla_personas.xlsx'
    workbook.save(response)
    return response