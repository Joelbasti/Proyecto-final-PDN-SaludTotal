from django.db import models
# Create your models here.

class Laboratorio(models.Model):
    LABORATORIO_CHOICES = [
        ('A', 'AstraZeneca'),
        ('B', 'Bayer'),
        ('N', 'Novartis'),
        ('P', 'Pfizer'),
        ('R', 'Roce'),
        ('S', 'Sanofi'),

    ]

    laboratorio = models.CharField(
        max_length=2,
        choices=LABORATORIO_CHOICES,
    )

    def __str__(self):
        return self.get_laboratorio_display()


class Categoria(models.Model):
    CATEGORIA_CHOICES = [
        ('AB', 'Antibioticos'),
        ('AD', 'Antidepresivos'),
        ('AG', 'Analgesicos'),
        ('AT', 'Antiviral'),
        ('S', 'Suplementos'),
        ('V', 'Vitaminas'),
    ]

    categoria = models.CharField(
        max_length=2,
        choices=CATEGORIA_CHOICES,
    )

    def __str__(self):
        return self.get_categoria_display()


class Medicamento(models.Model):
    nombre = models.CharField(max_length=40)
    precio = models.DecimalField(max_digits=5, decimal_places=2)
    stock = models.IntegerField()
    lote = models.CharField(max_length=12)
    stock_minimo = models.IntegerField(default=12)

    REQUISITOS_CHOICES = [
        ('S', 'SÍ'),
        ('N', 'NO'),
    ]

    requiere_receta = models.CharField(
        max_length=1,
        choices=REQUISITOS_CHOICES,
    )

    categoria = models.ForeignKey(Categoria, on_delete=models.SET_NULL, null=True, blank=True)
    laboratorio = models.ForeignKey(Laboratorio, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f'{self.nombre} ({self.laboratorio}) - Stock: {self.stock}'