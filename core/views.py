from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Usuario
from .serializers import UsuarioCadastroSerializer, UsuarioPerfilSerializer
from .services import alterar_senha, cadastrar_usuario, desativar_registro


class UsuarioViewSet(viewsets.ModelViewSet):
    serializer_class = UsuarioCadastroSerializer


    def get_permissions(self):
        if self.action == 'create':
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]


    def get_serializer_class(self):
        if self.action == 'create':
            return UsuarioCadastroSerializer
        return UsuarioPerfilSerializer


    def get_queryset(self):
        user = self.request.user
        queryset = Usuario.active_objects.all().order_by('nome')

        if not user.is_staff:
            return queryset.filter(id=user.id)

        tipo = self.request.query_params.get('tipo_usuario')
        if tipo in dict(Usuario.TIPO_USUARIO_CHOICES):
            queryset = queryset.filter(tipo_usuario=tipo)

        return queryset


    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            usuario = cadastrar_usuario(serializer.validated_data)
        except Exception as erro:
            return Response({'erro': str(erro)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(
            UsuarioPerfilSerializer(usuario).data,
            status=status.HTTP_201_CREATED,
        )


    def destroy(self, request, *args, **kwargs):
        usuario = self.get_object()

        if request.user.id != usuario.id and not request.user.is_staff:
            return Response(
                {'erro': 'Você não tem permissão para desativar esta conta.'},
                status=status.HTTP_403_FORBIDDEN,
            )

        desativar_registro(usuario)
        return Response(status=status.HTTP_204_NO_CONTENT)


    @action(detail=False, methods=['get'])
    def me(self, request):
        return Response(self.get_serializer(request.user).data, status=status.HTTP_200_OK)


    @action(detail=True, methods=['post'])
    def alterar_senha(self, request, pk=None):
        usuario = self.get_object()

        if request.user.id != usuario.id and not request.user.is_staff:
            return Response(
                {'erro': 'Você não tem permissão para alterar esta senha.'},
                status=status.HTTP_403_FORBIDDEN,
            )

        nova_senha = request.data.get('nova_senha')
        if not nova_senha:
            return Response(
                {'erro': 'Informe a nova_senha.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            alterar_senha(usuario.id, nova_senha)
        except Exception as erro:
            return Response({'erro': str(erro)}, status=status.HTTP_400_BAD_REQUEST)

        return Response({'mensagem': 'Senha alterada com sucesso.'}, status=status.HTTP_200_OK)
