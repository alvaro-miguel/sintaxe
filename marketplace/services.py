from django.db import transaction
from core.models import Usuario
from .models import Assinatura, Plano


@transaction.atomic
def criar_plano(professor_id, nome_plano, valor, num_redacoes):
    professor = Usuario.active_objects.get(id=professor_id)

    if professor.tipo_usuario != 'PROFESSOR':
        raise ValueError('Usuário identificado não é professor!')

    if not nome_plano or not nome_plano.strip():
        raise ValueError('Informe o nome do plano.')

    if valor is None or valor < 0:
        raise ValueError('O valor do plano não pode ser negativo.')

    if num_redacoes is None or num_redacoes < 1:
        raise ValueError('O plano deve ter ao menos 1 redação.')

    plano = Plano(
        nome_plano=nome_plano.strip(),
        professor=professor,
        num_redacoes=num_redacoes,
        valor=valor,
    )
    plano.save()
    return plano


@transaction.atomic
def assinar_plano(aluno_id, plano_id):
    plano = Plano.active_objects.get(id=plano_id)
    aluno = Usuario.active_objects.get(id=aluno_id)

    if aluno.tipo_usuario != 'ALUNO':
        raise ValueError('Usuário não é um aluno!')

    if Assinatura.active_objects.filter(aluno=aluno, plano=plano).exists():
        raise ValueError('Aluno já possui assinatura ativa deste plano.')

    assinatura = Assinatura(aluno=aluno, plano=plano)
    assinatura.save()
    return assinatura


@transaction.atomic
def cancelar_assinatura(assinatura_id, aluno_id):
    assinatura = Assinatura.active_objects.get(id=assinatura_id)

    if assinatura.aluno.id != aluno_id:
        raise ValueError('Aluno informado incorretamente!')

    assinatura.delete()  # soft delete
