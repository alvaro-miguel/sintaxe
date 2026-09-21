from django.db import models
from core.models import Usuario, Turma
from core.common_models import CommonModel

# Create your models here.

class Tema(CommonModel):
    turma = models.ForeignKey(Turma, on_delete=models.CASCADE, related_name='temas')
    tema = models.CharField(max_length=255)
    dataPublicacao = models.DateTimeField(auto_now_add=True)
    dataFimEntrega = models.DateTimeField()

    def __str__(self):
        return self.tema


class Redacao(CommonModel):
    STATUS_CHOICES = (
        ('RASCUNHO', 'Rascunho'),
        ('ENVIADA', 'Enviada'),
        ('PROCESSANDO', 'Processando'),
        ('CORRIGINDO', 'Corrigindo'),
        ('CORRIGIDA', 'Corrigida'),
    )
    aluno = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='redacoes', limit_choices_to={'tipoUsuario': 'ALUNO'})
    tema = models.ForeignKey(Tema, on_delete=models.CASCADE, related_name='redacoes')
    textoRedacao = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='RASCUNHO')
    dataEnvio = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('aluno', 'tema')

    def __str__(self):
        return f"Redação de {self.aluno.username} para o tema: {self.tema.tema}"


class Avaliacao(CommonModel):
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
