from django.db import models
from core.models import CommonModel, Usuario

# Create your models here.

class Plano(CommonModel):
    professor = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name="planos", limit_choices_to={'tipo_usuario': 'PROFESSOR'})
    valor = models.DecimalField(max_digits=6, decimal_places=2)
    num_redacoes = models.PositiveIntegerField()
    nome_plano = models.CharField(max_length=255)


    @property
    def is_free(self):
        return self.valor == 0


    @property
    def num_assinantes(self):
        return self.assinaturas.filter(ativo=True).count()


    def __str__(self):
        return f"Plano: {self.nome_plano} - ofertado por: Prof. {self.professor.nome}"


class Assinatura(CommonModel):
    plano = models.ForeignKey(Plano, on_delete=models.PROTECT, related_name="assinaturas")
    aluno = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name="assinaturas", limit_choices_to={'tipo_usuario': 'ALUNO'})


    @property
    def redacoes_enviadas(self):
        return self.redacoes.filter(ativo=True).count()


    @property
    def saldo_redacoes(self):
        return (self.plano.num_redacoes - self.redacoes_enviadas)


    @property
    def is_valid(self):
        return (self.ativo and self.saldo_redacoes > 0)


    def __str__(self):
        return f"Assinatura {self.id} do aluno {self.aluno.nome}"


