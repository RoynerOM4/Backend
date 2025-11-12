from django.db import models
from django.contrib.auth.models import AbstractUser


class Rol(models.Model):
    nombre = models.CharField(max_length=20)

    def __str__(self):
        return self.nombre
    


class Usuario(AbstractUser):
    nombre_completo = models.CharField(max_length=150, blank=True, null=True, unique=True)
    correo_institucional = models.EmailField(unique=True)
    estado = models.BooleanField(default=True)
    rol = models.ForeignKey(Rol, on_delete=models.CASCADE, null=True)

    USERNAME_FIELD = 'correo_institucional'
    REQUIRED_FIELDS = ['nombre_completo']
    EMAIL_FIELD = 'correo_institucional'

    def __str__(self):
        return self.correo_institucional
    
    """ registrar
    iniciar_sesion
    recuperar_contrasenia
    validar_correo """