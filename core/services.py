import uuid
from django.db import transaction
from core.models import Usuario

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
def desativar_registro(self):
    lixo = uuid.uuid4().hex[:8]

    if hasattr(self, 'email') and self.email:
        self.email = f"del_{lixo}_{self.email}"

    if hasattr(self, 'username') and self.username:
        self.username = f"del_{lixo}_{self.username}"

    self.save()
    self.delete()


@transaction.atomic
def alterar_senha(usuario_id, nova_senha):
    usuario = Usuario.objects.get(id=usuario_id)
    usuario.set_password(nova_senha)
    usuario.save()

    return usuario
