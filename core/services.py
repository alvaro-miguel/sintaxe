import uuid
from django.db import transaction
from core.models import Usuario, Endereco, Escola, Turma

@transaction.atomic
def cadastrar_usuario(dados, tipo_usuario):
    usuario = Usuario.objects.create(
        username=dados.get('username'),
        nome=dados.get('nome'),
        email=dados.get('email'),
        tipo_usuario=tipo_usuario,
        telefone=dados.get('telefone')
    )

    if dados.get('password'):
        usuario.set_password(dados.get('password'))
        usuario.save()

    return usuario


@transaction.atomic
def cadastrar_escola(dados_escola, dados_endereco):
    endereco = Endereco.objects.create(**dados_endereco)

    escola = Escola.objects.create(
        nome=dados_escola.get('nome'),
        cnpj=dados_escola.get('cnpj'),
        telefone=dados_escola.get('telefone'),
        email=dados_escola.get('email'), 
        endereco=endereco
    )

    dados_coordenacao = {
        'nome': dados_escola.get('nome'),
        'username': dados_escola.get('cnpj'),
        'email': dados_escola.get('email'),
        'telefone': dados_escola.get('telefone'),
        'password': dados_escola.get('password')
    }

    escola_usuario = cadastrar_usuario(dados_coordenacao, tipo_usuario='COORDENACAO')
    escola.membros.add(escola_usuario)

    return escola


@transaction.atomic
def criar_turma(professor_id, escola_id):
    professor = Usuario.objects.get(id=professor_id, tipo_usuario='PROFESSOR')
    escola = Escola.objects.get(id=escola_id)
    
    codigo_gerado = uuid.uuid4().hex[:6].upper()
    
    turma = Turma.objects.create(
        codigo_turma=codigo_gerado,
        professor=professor,
        escola=escola
    )

    return turma


@transaction.atomic
def vincular_aluno_turma(codigo_turma, aluno_id):
    turma = Turma.objects.select_for_update().get(codigo_turma=codigo_turma)
    aluno = Usuario.objects.get(id=aluno_id, tipo_usuario='ALUNO')
    
    turma.alunos.add(aluno)

    return turma


@transaction.atomic
def desativar_registro(obj):
    lixo = uuid.uuid4().hex[:8]

    if hasattr(obj, 'email') and obj.email:
        obj.email = f"del_{lixo}_{obj.email}"

    if hasattr(obj, 'username') and obj.username:
        obj.username = f"del_{lixo}_{obj.username}"

    obj.save()

    if isinstance(obj, Escola):
        for membro in obj.membros.all():
            desativar_registro(membro)

    obj.delete()


@transaction.atomic
def desvincular_aluno_turma(turma_id, aluno_id):
    turma = Turma.objects.select_for_update().get(id=turma_id)
    aluno = Usuario.objects.get(id=aluno_id, tipo_usuario='ALUNO')

    turma.alunos.remove(aluno)
    return turma


@transaction.atomic
def alterar_senha(usuario_id, nova_senha):
    usuario = Usuario.objects.get(id=usuario_id)
    usuario.set_password(nova_senha)

    usuario.save()
    return usuario