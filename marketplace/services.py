from django.db import transaction
from core.models import Usuario
from .models import Plano, Assinatura

@transaction.atomic
def criar_plano(professor_id, nome_plano, valor, num_redacoes):
    professor = Usuario.objects.get(id=professor_id)
    if(professor.tipo_usuario != 'PROFESSOR'):
        raise ValueError("Usuário identificado não é professor!")

    plano = Plano.objects.create(
        nome_plano=nome_plano,
        professor=professor,
        num_redacoes=num_redacoes,
        valor=valor
    )

    return plano


@transaction.atomic
def assinar_plano(aluno_id, plano_id):
    plano = Plano.objects.get(id=plano_id)
    if(plano.ativo != True):
        raise ValueError("Plano não está ativo")
    
    aluno = Usuario.objects.get(id=aluno_id)
    if(aluno.tipo_usuario != 'ALUNO'):
        raise ValueError("Usuário não é um aluno!")

    assinatura = Assinatura.objects.create(
        aluno=aluno,
        plano=plano
    )

    return assinatura


@transaction.atomic
def cancelar_assinatura(assinatura_id, aluno_id):
    assinatura = Assinatura.objects.get(id=assinatura_id)
    if(assinatura.aluno.id != aluno_id):
        raise ValueError("Aluno informado incorretamente!")

    assinatura.delete()
