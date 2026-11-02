from django.db import transaction
from django.utils import timezone
from avaliacao.models import Avaliacao, Redacao, Tema
from core.models import Usuario
from marketplace.models import Assinatura


@transaction.atomic
def submeter_redacao(aluno_id, tema_id, texto_redacao, assinatura_id):
    aluno = Usuario.active_objects.get(id=aluno_id, tipo_usuario='ALUNO')
    assinatura = Assinatura.active_objects.get(id=assinatura_id)
    tema = Tema.active_objects.get(id=tema_id)

    if not texto_redacao or not texto_redacao.strip():
        raise ValueError('Redação vazia!')

    if assinatura.aluno.id != aluno_id:
        raise ValueError('Aluno não possui assinatura!')

    if tema.professor_id!= assinatura.plano.professor_id:
        raise ValueError("Este tema não pertence ao professor do plano assinado!")

    existente = Redacao.active_objects.filter(
        assinatura=assinatura, aluno=aluno, tema=tema,
    ).first()

    if existente is None and not assinatura.is_valid:
        raise ValueError('Assinatura inativa ou saldo de redações esgotado!')

    if tema.data_entrega and timezone.now() > tema.data_entrega:
        raise ValueError('O prazo para entrega desta redação já foi encerrado.')

    redacao, created = Redacao.active_objects.get_or_create(
        assinatura=assinatura,
        aluno=aluno,
        tema=tema,
        defaults={'texto_redacao': texto_redacao, 'status': 'ENVIADA'},
    )

    if not created:
        redacao.texto_redacao = texto_redacao
        redacao.status = 'ENVIADA'
        redacao.save()

    return redacao


@transaction.atomic
def nota_IA(id_redacao):
    redacao = Redacao.active_objects.select_for_update().get(id=id_redacao)

    notas = {
        'c1': 160,
        'c2': 120,
        'c3': 160,
        'c4': 160,
        'c5': 120,
        'nota_final': 720,
        'feedback_IA': 'Feedback gerado automaticamente pela IA...',
    }

    avaliacao, _ = Avaliacao.objects.get_or_create(redacao=redacao)
    avaliacao.ativo = True
    avaliacao.deletado_em = None
    avaliacao.c1 = notas['c1']
    avaliacao.c2 = notas['c2']
    avaliacao.c3 = notas['c3']
    avaliacao.c4 = notas['c4']
    avaliacao.c5 = notas['c5']
    avaliacao.nota_final = notas['nota_final']
    avaliacao.feedback_IA = notas['feedback_IA']
    avaliacao.feedback_professor = ''
    avaliacao.save()

    redacao.status = 'NOTA_PROVISORIA'
    redacao.save()

    return avaliacao


@transaction.atomic
def criar_tema(professor_id, titulo_tema, data_entrega):
    professor = Usuario.active_objects.get(id=professor_id)

    if professor.tipo_usuario != 'PROFESSOR':
        raise ValueError('Usuário identificado não é professor!')

    if not titulo_tema or not titulo_tema.strip():
        raise ValueError('Informe o título do tema.')

    tema = Tema(
        professor=professor,
        titulo=titulo_tema.strip(),
        data_entrega=data_entrega,
    )
    tema.save()
    return tema


@transaction.atomic
def nota_professor(redacao_id, professor_id, notas_acuradas):
    redacao = (
        Redacao.active_objects
        .select_for_update()
        .select_related('assinatura__plano__professor')
        .get(id=redacao_id)
    )

    if redacao.professor_corretor.id != professor_id:
        raise PermissionError('Professor não é o corretor responsável por esta redação.')

    competencias = ('c1', 'c2', 'c3', 'c4', 'c5')
    faltando = [campo for campo in competencias if notas_acuradas.get(campo) is None]
    if faltando:
        raise ValueError(f"Notas ausentes: {', '.join(faltando)}.")

    for campo in competencias:
        valor = notas_acuradas[campo]
        if valor < 0 or valor > 200 or valor % 40 != 0:
            raise ValueError(f'{campo} deve ser múltiplo de 40 entre 0 e 200.')

    avaliacao = Avaliacao.active_objects.get(redacao=redacao)

    for campo in competencias:
        setattr(avaliacao, campo, notas_acuradas[campo])

    avaliacao.nota_final = sum(notas_acuradas[campo] for campo in competencias)
    avaliacao.feedback_professor = notas_acuradas.get('feedback_professor') or ''
    avaliacao.professor = Usuario.active_objects.get(id=professor_id)
    avaliacao.save()

    redacao.status = 'NOTA_ACURADA'
    redacao.save()

    return avaliacao
