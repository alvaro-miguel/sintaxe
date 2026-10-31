from django.db import transaction
from django.utils import timezone
from core.models import Usuario
from avaliacao.models import Tema, Redacao, Avaliacao
from marketplace.models import Assinatura


@transaction.atomic
def submeter_redacao(aluno_id, tema_id, texto_redacao, assinatura_id):

    aluno = Usuario.active_objects.get(id=aluno_id, tipo_usuario='ALUNO')
    assinatura = Assinatura.active_objects.get(id=assinatura_id)
    tema = Tema.active_objects.get(id=tema_id)

    if len(texto_redacao.split()) == 0:
        raise ValueError("Redação vazia!")

    if assinatura.aluno.id != aluno_id:
        raise ValueError("Aluno não possui assinatura!")

    if timezone.now() > tema.data_entrega:
        raise ValueError("O prazo para entrega desta redação já foi encerrado.")

    if assinatura.saldo_redacoes == 0:
        raise ValueError("O saldo de redações disponívels esgotou!")

    redacao, created = Redacao.active_objects.get_or_create(
        assinatura=assinatura,
        aluno=aluno, 
        tema=tema,
        defaults={'texto_redacao': texto_redacao, 'status': 'ENVIADA'}
    )
    
    if not created:
        redacao.texto_redacao = texto_redacao
        redacao.status = 'ENVIADA'
        redacao.save()

    return redacao


@transaction.atomic
def nota_IA(id_redacao):

    redacao = Redacao.active_objects.select_for_update().get(id=id_redacao)
    
    #simulando chamada do tensorflow, a implementação real importa o modelo treinado
    # Ex: notas = run_model_prediction(redacao.textoRedacao)
    notas = {
        'c1': 160,
        'c2': 120,
        'c3': 160,
        'c4': 160,
        'c5': 120,
        'nota_final': 720,
        'feedback_IA': "Feedback gerado automaticamente pela IA...",
        'feedback_professor': "..."
    }

    avaliacao, _ = Avaliacao.active_objects.get_or_create(redacao=redacao)
    avaliacao.c1 = notas['c1']
    avaliacao.c2 = notas['c2']
    avaliacao.c3 = notas['c3']
    avaliacao.c4 = notas['c4']
    avaliacao.c5 = notas['c5']
    avaliacao.nota_final = notas['nota_final']
    avaliacao.feedback_IA = notas['feedback_IA']
    avaliacao.feedback_professor = notas['feedback_professor']
    avaliacao.save()

    redacao.status = 'NOTA_PROVISORIA'
    redacao.save()

    return avaliacao


@transaction.atomic
def criar_tema(professor_id, titulo_tema, data_entrega):
    professor=Usuario.active_objects.get(id=professor_id)

    novo_tema = Tema(
        professor=professor,
        titulo = titulo_tema,
        data_entrega=data_entrega
    )

    novo_tema.save()
    return novo_tema


@transaction.atomic
def nota_professor(redacao_id, professor_id, notas_acuradas):
    redacao = Redacao.active_objects.select_for_update().get(id=redacao_id)

    if redacao.professor_corretor.id != professor_id:
        raise PermissionError("Professor errado!")

    avaliacao = Avaliacao.active_objects.get(redacao=redacao)

    avaliacao.c1 = notas_acuradas.get('c1')
    avaliacao.c2 = notas_acuradas.get('c2')
    avaliacao.c3 = notas_acuradas.get('c3')
    avaliacao.c4 = notas_acuradas.get('c4')
    avaliacao.c5 = notas_acuradas.get('c5')
    avaliacao.nota_final = notas_acuradas.get('nota_final')
    avaliacao.feedback_professor = notas_acuradas.get('feedback_professor')
    avaliacao.professor = Usuario.active_objects.get(id=professor_id)

    avaliacao.save()
    redacao.status = 'NOTA_ACURADA'
    redacao.save()

    return avaliacao