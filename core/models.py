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
        ('COORDENACAO','Coordenacao'),
    )
    email = models.EmailField(unique=True)
    telefone = models.CharField(max_length=15)
    tipo_usuario = models.CharField(max_length=20, choices=TIPO_USUARIO_CHOICES)
    matricula = models.CharField(max_length=20, null=True, blank=True)

    def __str__(self):
        return f"({self.get_tipo_usuario_display()}) - {self.username}"


class Endereco(CommonModel):
    cep = models.CharField(max_length=9)
    estado = models.CharField(max_length=2)
    cidade = models.CharField(max_length=100)
    bairro = models.CharField(max_length=100)
    rua = models.CharField(max_length=255)
    numero_endereco = models.CharField(max_length=10)

    def __str__(self):
        return f"{self.numero_endereco} - {self.rua}, {self.cidade}({self.estado})"


class Escola(CommonModel):
    nome = models.CharField(max_length=50)
    telefone = models.CharField(max_length=15)
    cnpj = models.CharField(max_length=18)
    endereco = models.OneToOneField(Endereco, on_delete=models.CASCADE, related_name='escola')
    membros = models.ManyToManyField(Usuario, related_name='escolas')

    def __str__(self):
        return f"{self.nome} - CNPJ: {self.cnpj}"


class Turma(CommonModel):
    escola = models.ForeignKey(Escola, on_delete=models.CASCADE, related_name='turmas')
    professor = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='turmas_ministradas', limit_choices_to={'tipo_usuario': 'PROFESSOR'})
    alunos = models.ManyToManyField(Usuario, related_name='turmas_matriculadas', limit_choices_to={'tipo_usuario': 'ALUNO'})
    codigo_turma = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return f"Turma: {self.codigo_turma} | EScola: {self.escola.nome} | Ministrada por: {self.professor}"