from django.db import models
from django.utils import timezone
from django.contrib.auth.models import AbstractUser 

class ActiveManager(models.Manager):

    def get_queryset(self):
        return super().get_queryset().filter(ativo=True)


class DeletedManager(models.Manager):

    def get_queryset(self):
        return super().get_queryset().filter(ativo=False)


class CommonModel(models.Model):
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)
    deletado_em = models.DateTimeField(null=True, blank=True)
    ativo = models.BooleanField(default=True)

    objects = models.Manager()
    active_objects = ActiveManager()
    deleted_objects = DeletedManager()

    class Meta:
        abstract = True

    def delete(self, using=None, keep_parents=False):
        self.ativo = False
        self.deletado_em = timezone.now()
        self.save()

    def hard_delete(self):
        super().delete()


class Usuario(AbstractUser, CommonModel):
    TIPO_USUARIO_CHOICES = (
        ('ALUNO', 'Aluno'),
        ('PROFESSOR', 'Professor'),
    )
    nome = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    telefone = models.CharField(max_length=15)
    tipo_usuario = models.CharField(max_length=20, choices=TIPO_USUARIO_CHOICES)


    @property
    def is_aluno(self):
        return self.tipo_usuario == 'ALUNO'

    @property
    def is_professor(self):
        return self.tipo_usuario == 'PROFESSOR'

    def __str__(self):
        return f"({self.get_tipo_usuario_display()}) - {self.username}"