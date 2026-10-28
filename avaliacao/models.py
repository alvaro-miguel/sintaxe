from django.db import models
from core.models import Usuario, CommonModel
from marketplace.models import Assinatura

# Create your models here.


class Tema(CommonModel):
    professor = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name="temas", limit_choices_to={'tipo_usuario': 'PROFESSOR'})
    titulo = models.CharField(max_length=255)
    data_entrega = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.titulo


class Redacao(CommonModel):
    STATUS_CHOICES = (
        ('ENVIADA', 'Enviada'),
        ('PROCESSANDO', 'Processando'),
        ('NOTA_PROVISORIA', 'Nota Provisória'),
        ('NOTA_ACURADA', 'Nota Acurada - Professor'),
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ENVIADA')
    assinatura = models.ForeignKey(Assinatura, on_delete=models.PROTECT, related_name="redacoes")
    aluno = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='redacoes', limit_choices_to={'tipo_usuario': 'ALUNO'})
    tema = models.ForeignKey(Tema, on_delete=models.PROTECT ,related_name='redacoes')
    texto_redacao = models.TextField()


    @property
    def professor_corretor(self):
        return self.assinatura.plano.professor


    def __str__(self):
        return f"Redação: {self.id} - Aluno: {self.aluno.nome}"


class Avaliacao(CommonModel):
    redacao = models.OneToOneField(Redacao, on_delete=models.CASCADE, related_name='avaliacao')
    professor = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, blank=True, related_name='avaliacoes', limit_choices_to={'tipo_usuario': 'PROFESSOR'})
    c1 = models.PositiveIntegerField(default=0)
    c2 = models.PositiveIntegerField(default=0)
    c3 = models.PositiveIntegerField(default=0)
    c4 = models.PositiveIntegerField(default=0)
    c5 = models.PositiveIntegerField(default=0)
    nota_final = models.PositiveIntegerField(default=0)
    feedback_IA = models.TextField()
    feedback_professor = models.TextField(blank=True)
    

    def __str__(self):
        return f"Avaliação da redação {self.redacao.id} de {self.redacao.aluno.nome}"
