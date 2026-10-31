import uuid
from django.db import transaction
from core.models import Usuario

@transaction.atomic
def cadastrar_usuario(dados, tipo_usuario):
    usuario = Usuario(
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
def desativar_registro(usuario:Usuario):
    lixo = uuid.uuid4().hex[:8]

    if usuario.email:
        usuario.email = f"del_{lixo}_{usuario.email}"

    if usuario.username:
        usuario.username = f"del_{lixo}_{usuario.email}"

    usuario.delete()


@transaction.atomic
def alterar_senha(usuario_id, nova_senha):
    usuario = Usuario.objects.get(id=usuario_id)
    usuario.set_password(nova_senha)
    usuario.save()

    return usuario
