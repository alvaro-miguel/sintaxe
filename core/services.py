from django.db import transaction
from .models import Usuario, Turma, Escola, Endereco


@transaction.atomic
def cadastrar_aluno_turma(aluno_id, codigo_turma):

    turma = Turma.objects.filter(codigoTurma=codigo_turma).first()
    aluno = Usuario.objects.filter(id=aluno_id).first()

    if not turma:
        return {"sucesso": False, "mensagem": "Turma não encontrada"}

    if not aluno:
         return {"Sucesso": False, "mensagem": "Aluno não cadastrado"}
    
    if aluno.tipoUsuario != 'ALUNO':
            return {"sucesso": False, "mensagem": "Este usuário não é aluno"}
    
    if aluno in turma.alunos.all():
         return {"sucesso": False, "mensagem": "Aluno já está na turma"}

    turma.alunos.add(aluno)

    return {
        "sucesso": True, 
        "mensagem": f"Aluno matriculado com sucesso na turma {turma.codigoTurma}!"
    }


@transaction.atomic
def cadastrar_instituicao(dados_escola, dados_endereco):
     instituicao_ensino = Escola.objects.create(dados_escola)
     endereco_instituicao = Escola.endereco.get_object(**dados_endereco)

     if not instituicao_ensino:
          return {"sucesso": False, "mensagem": "Escola não cadastrada"}

     if not endereco_instituicao:
          return {"sucesso": False, "mensagem": "Escola não possui endereço"}

     instituicao_ensino.save()