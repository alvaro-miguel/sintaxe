from django.db import models
from django.contrib.auth.models import AbstractUser

class Usuario(AbstractUser):
    TIPO_USUARIO_CHOICES = (
        ('ALUNO', 'Aluno'),
        ('PROFESSOR', 'Professor'),
    )
    tipoUsuario = models.CharField(max_length=10, choices=TIPO_USUARIO_CHOICES)
    matricula = models.CharField(max_length=20, unique=True, null=True, blank=True)
    telefone = models.CharField(max_length=20, null=True, blank=True)

    def __str__(self):
        return f"{self.username} ({self.get_tipoUsuario_display()})"


class Endereco(models.Model):
    cep = models.CharField(max_length=9)
    estado = models.CharField(max_length=2)
    cidade = models.CharField(max_length=100)
    bairro = models.CharField(max_length=100)
    rua = models.CharField(max_length=255)
    numeroCasa = models.CharField(max_length=10)

    def __str__(self):
        return f"{self.rua}, {self.numeroCasa} - {self.cidade}/{self.estado}"


class Escola(models.Model):
    nome = models.CharField(max_length=255)
    cnpj = models.CharField(max_length=18, unique=True)
    telefone = models.CharField(max_length=20)
    email = models.EmailField()
    endereco = models.OneToOneField(Endereco, on_delete=models.CASCADE, related_name='escola')
    membros = models.ManyToManyField(Usuario, related_name='escolas')

    def __str__(self):
        return self.nome


class Turma(models.Model):
    escola = models.ForeignKey(Escola, on_delete=models.CASCADE, related_name='turmas')
    professor = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='turmas_ministradas', limit_choices_to={'tipoUsuario': 'PROFESSOR'})
    alunos = models.ManyToManyField(Usuario, related_name='turmas_matriculadas', limit_choices_to={'tipoUsuario': 'ALUNO'})
    codigoTurma = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return f"Turma {self.codigoTurma} - {self.escola.nome}"






