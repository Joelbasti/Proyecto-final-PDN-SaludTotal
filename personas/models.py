from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class Domicilio(models.Model):
    ciudad = models.CharField(max_length=50)
    parroquia = models.CharField(max_length=50)
    direccion = models.CharField( max_length=50)


    def __str__(self):
        return F'Domicilio {self.ciudad} {self.parroquia} {self.direccion}'


class Telefono(models.Model):
    numero = models.CharField(max_length=10)

    def __str__(self):
        return F'Telefono {self.numero}'


class Persona(models.Model): #lo unico que cambia es el nombre de la clase
    nombre = models.CharField(max_length=30)
    apellido = models.CharField(max_length=30)
    email = models.CharField(max_length=30)
    edad = models.IntegerField()
    SEXO_CHOICES = [
        ('M', 'Masculino'),
        ('F', 'Femenino')
    ]
    sexo = models.CharField(
        max_length=1,
        choices=SEXO_CHOICES,
    )

    domicilio = models.ForeignKey(Domicilio,on_delete=models.SET_NULL,null=True)
    telefono = models.ForeignKey(Telefono, on_delete=models.SET_NULL, null=True, blank=True)
    usuario = models.OneToOneField(User, on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='perfil_persona')

    ESTADO_CHOICES = [
        ('A', 'Activo'),
        ('I', 'Inactivo')
    ]

    estado = models.CharField(
        max_length=1,
        choices=ESTADO_CHOICES,
    )

    def __str__(self):
        return F'{self.nombre} {self.apellido}'