from django.db import transaction
from core.models import Usuario, Endereco, Escola, Turma
from core.validations import validate_params

@transaction.atomic
def cadastrar_aluno(dados_usuario):
    validate_params(dados_usuario)

    aluno = Usuario.objects.create(
        username=dados_usuario.get('username'),
        email=dados_usuario.get('email'),
        tipoUsuario='ALUNO',
        matricula=dados_usuario.get('matricula'),
        telefone=dados_usuario.get('telefone')
    )

    if 'password' in dados_usuario:
        aluno.set_password(dados_usuario['password'])
        aluno.save()

    return aluno


@transaction.atomic
def cadastrar_escola(dados_escola, dados_endereco):
    validate_params(dados_escola, dados_endereco)

    endereco = Endereco.objects.create(**dados_endereco)

    escola = Escola.objects.create(
        nome=dados_escola.get('nome'),
        cnpj=dados_escola.get('cnpj'),
        telefone=dados_escola.get('telefone'),
        email=dados_escola.get('email'),
        endereco=endereco
    )

    return escola

@transaction.atomic
def cadastrar_turma(dados_turma, professor_id, escola_id):
    validate_params(dados_turma, professor_id, escola_id)

    professor = Usuario.objects.get(id=professor_id, tipoUsuario='PROFESSOR')
    escola = Escola.objects.get(id=escola_id)
    turma = Turma.objects.create(
        codigoTurma=dados_turma.get('codigoTurma'),
        professor=professor,
        escola=escola
    )

    return turma

@transaction.atomic
def matricular_aluno(codigo_turma, aluno_id):
    validate_params(codigo_turma, aluno_id)
    
    turma = Turma.objects.select_for_update().get(codigoTurma=codigo_turma)
    aluno = Usuario.objects.get(id=aluno_id, tipoUsuario='ALUNO')
    turma.alunos.add(aluno)

    return turma

