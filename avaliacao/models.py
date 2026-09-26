from django.db import models
from core.models import Usuario, Turma

# Create your models here.

class Tema(models.Model):
    turma = models.ForeignKey(Turma, on_delete=models.CASCADE, related_name='temas')
    tema = models.CharField(max_length=255)
    dataPublicacao = models.DateTimeField(auto_now_add=True)
    dataFimEntrega = models.DateTimeField()

    def __str__(self):
        return self.tema


class Redacao(models.Model):
    STATUS_CHOICES = (
        ('ENVIADA', 'Enviada'),
        ('PROCESSANDO', 'Processando'),
        ('NOTA_PROVISORIA', 'Nota Provisória'),
        ('NOTA_ACURADA', 'Nota Acurada - Professor'),
    )
    aluno = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='redacoes', limit_choices_to={'tipo_usuario': 'ALUNO'})
    tema = models.ForeignKey(Tema, on_delete=models.CASCADE, related_name='redacoes')
    textoRedacao = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ENVIADA')
    dataEnvio = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('aluno', 'tema')

    def __str__(self):
        return f"Redação de {self.aluno.username} para o tema: {self.tema.tema}"


class Avaliacao(models.Model):
    redacao = models.OneToOneField(Redacao, on_delete=models.CASCADE, related_name='avaliacao')
    c1 = models.IntegerField(default=0)
    c2 = models.IntegerField(default=0)
    c3 = models.IntegerField(default=0)
    c4 = models.IntegerField(default=0)
    c5 = models.IntegerField(default=0)
    notaFinal = models.IntegerField(default=0)
    feedbackTexto = models.TextField()

    def __str__(self):
        return f"Avaliação da {self.redacao}"
