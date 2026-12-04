import uuid
from django.db import transaction
from core.models import Usuario


@transaction.atomic
def cadastrar_usuario(dados, tipo_usuario=None):
    tipo = tipo_usuario or dados.get('tipo_usuario')

    if tipo not in dict(Usuario.TIPO_USUARIO_CHOICES):
        raise ValueError('Tipo de usuário inválido.')

    if not tipo:
        raise ValueError('Tipo de usuário não explicitado')

    usuario = Usuario(
        username=dados.get('username'),
        nome=dados.get('nome'),
        email=dados.get('email'),
        tipo_usuario=tipo,
        telefone=dados.get('telefone'),
    )

    if dados.get('password'):
        usuario.set_password(dados.get('password'))

    usuario.save()
    return usuario


@transaction.atomic
def desativar_registro(usuario: Usuario):
    lixo = uuid.uuid4().hex[:8]

    if usuario.email:
        email_original = usuario.email
        usuario.email = f"del_{lixo}_{email_original}"

    if usuario.username:
        username_original = usuario.username
        usuario.username = f"del_{lixo}_{username_original}"

    usuario.is_active = False
    usuario.save()
    usuario.delete()

    if usuario.is_professor:
        for plano in usuario.planos.filter(ativo=True):
            plano.delete()
        for tema in usuario.temas.filter(ativo=True):
            tema.delete()

    if usuario.is_aluno:
        for assinatura in usuario.assinaturas.filter(ativo=True):
            assinatura.delete()


@transaction.atomic
def alterar_senha(usuario_id, nova_senha):
    usuario = Usuario.active_objects.get(id=usuario_id)
    usuario.set_password(nova_senha)
    usuario.save()
    return usuario
