from django.db import transaction
from django.utils import timezone
from core.models import Usuario, Turma
from avaliacao.models import Tema, Redacao, Avaliacao


@transaction.atomic
def submeter_redacao(aluno_id, tema_id, texto_redacao):

    if len(texto_redacao.split()) == 0:
        raise ValueError("Redação vazia!")

    aluno = Usuario.objects.get(id=aluno_id, tipo_usuario='ALUNO')
    tema = Tema.objects.get(id=tema_id)

    if timezone.now() > tema.data_entrega:
        raise ValueError("O prazo para entrega desta redação já foi encerrado.")

    redacao, created = Redacao.objects.get_or_create(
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

    redacao = Redacao.objects.select_for_update().get(id=id_redacao)
    
    #simulando chamada do tensorflow, a implementação real importa o modelo treinado
    # Ex: notas = run_model_prediction(redacao.textoRedacao)
    notas = {
        'c1': 160,
        'c2': 120,
        'c3': 160,
        'c4': 160,
        'c5': 120,
        'nota_final': 720,
        'feedback': "Feedback gerado automaticamente pela IA..."
    }

    avaliacao, _ = Avaliacao.objects.get_or_create(redacao=redacao)
    avaliacao.c1 = notas['c1']
    avaliacao.c2 = notas['c2']
    avaliacao.c3 = notas['c3']
    avaliacao.c4 = notas['c4']
    avaliacao.c5 = notas['c5']
    avaliacao.nota_final = notas['nota_final']
    avaliacao.feedback = notas['feedback']
    avaliacao.save()

    redacao.status = 'NOTA_PROVISORIA'
    redacao.save()

    return avaliacao


@transaction.atomic
def criar_tema(turma_id, titulo_tema, data_entrega):

    turma = Turma.objects.get(id=turma_id)

    novo_tema = Tema.objects.create(
        turma=turma,
        tema = titulo_tema,
        data_entrega=data_entrega
    )

    return novo_tema


@transaction.atomic
def nota_professor(redacao_id, professor_id, notas_acuradas):
    redacao = Redacao.objects.select_for_update().get(id=redacao_id)

    if redacao.tema.turma.professor.id != professor_id:
        raise PermissionError("Turma errada!")

    avaliacao = Avaliacao.objects.get(redacao=redacao)

    avaliacao.c1 = notas_acuradas.get('c1')
    avaliacao.c2 = notas_acuradas.get('c2')
    avaliacao.c3 = notas_acuradas.get('c3')
    avaliacao.c4 = notas_acuradas.get('c4')
    avaliacao.c5 = notas_acuradas.get('c5')
    avaliacao.nota_final = notas_acuradas.get('nota_final')
    avaliacao.feedback = notas_acuradas.get('feedback')

    avaliacao.save()

    redacao.status = 'NOTA_ACURADA'
    redacao.save()

    return avaliacao