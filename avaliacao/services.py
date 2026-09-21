from django.db import transaction
from django.utils import timezone
from core.models import Usuario
from avaliacao.models import Tema, Redacao, Avaliacao


@transaction.atomic
def submeter_redacao(aluno_id, tema_id, texto_redacao):

    if len(texto_redacao.split()) < 50:
        raise ValueError("A redação deve conter no mínimo 50 palavras.")

    aluno = Usuario.objects.get(id=aluno_id, tipoUsuario='ALUNO')
    tema = Tema.objects.get(id=tema_id)

    if timezone.now() > tema.dataFimEntrega:
        raise ValueError("O prazo para entrega desta redação já foi encerrado.")

    redacao, created = Redacao.objects.get_or_create(
        aluno=aluno, 
        tema=tema,
        defaults={'textoRedacao': texto_redacao, 'status': 'PROCESSANDO'}
    )
    
    if not created:
        redacao.textoRedacao = texto_redacao
        redacao.status = 'PROCESSANDO'
        redacao.save()

    return redacao

@transaction.atomic
def corrigir_redacao_ia(id_redacao):

    redacao = Redacao.objects.select_for_update().get(id=id_redacao)
    
    #simulando chamada do tensorflow, a implementação real importa o modelo treinado
    # Ex: notas = run_model_prediction(redacao.textoRedacao)
    notas = {
        'c1': 160,
        'c2': 120,
        'c3': 160,
        'c4': 160,
        'c5': 120,
        'notaFinal': 720,
        'feedback': "Feedback gerado automaticamente pela IA..."
    }

    avaliacao, _ = Avaliacao.objects.get_or_create(redacao=redacao)
    avaliacao.c1 = notas['c1']
    avaliacao.c2 = notas['c2']
    avaliacao.c3 = notas['c3']
    avaliacao.c4 = notas['c4']
    avaliacao.c5 = notas['c5']
    avaliacao.notaFinal = notas['notaFinal']
    avaliacao.feedbackTexto = notas['feedback']
    avaliacao.save()

    redacao.status = 'CORRIGINDO'
    redacao.save()

    return avaliacao

