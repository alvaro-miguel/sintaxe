from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import Usuario
from .serializers import UsuarioSerializer
from .services import cadastrar_usuario, desativar_registro, alterar_senha 


class UsuarioViewSet(viewsets.ModelViewSet):
    queryset = Usuario.active_objects.all().order_by('nome') 
    serializer_class = UsuarioSerializer

    def get_permissions(self):
        if self.action == 'create':
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]


    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        try:
            tipo = request.data.get('tipo_usuario', 'ALUNO')
            usuario = cadastrar_usuario(serializer.validated_data, tipo_usuario=tipo)
            return Response(UsuarioSerializer(usuario).data, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({'erro': str(e)}, status=status.HTTP_400_BAD_REQUEST)


    def destroy(self, request, *args, **kwargs):
        try:                
            usuario = self.get_object()

            if request.user.id != usuario.id and not request.user.is_staff:
                return Response({'erro': 'Você não tem permissão para desativar esta conta.'}, status=status.HTTP_403_FORBIDDEN)
            
            desativar_registro(usuario)
            return Response(status=status.HTTP_204_NO_CONTENT)
        except Exception as e:
            return Response({'erro': str(e)}, status=status.HTTP_400_BAD_REQUEST)


    def list(self, request, *args, **kwargs):
        try:
            tipo = request.query_params.get('tipo_usuario')
            if tipo:
                usuarios = Usuario.active_objects.filter(tipo_usuario=tipo)
            else:
                usuarios = Usuario.active_objects.all()

            return Response(UsuarioSerializer(usuarios, many=True).data, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'erro': str(e)}, status=status.HTTP_400_BAD_REQUEST)


    @action(detail=True, methods=['post'])
    def alterar_senha(self, request, pk=None):
        try:
            usuario = self.get_object()
            if request.user.id != usuario.id:
                 return Response({'erro': 'Você não tem permissão para alterar esta senha.'}, status=status.HTTP_403_FORBIDDEN)
            
            nova_senha = request.data.get('nova_senha')

            if not nova_senha:
                return Response({'erro': 'Informe a nova_senha.'}, status=status.HTTP_400_BAD_REQUEST)

            alterar_senha(usuario.id, nova_senha)
            return Response({'mensagem': 'Senha alterada com sucesso.'}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'erro': str(e)}, status=status.HTTP_400_BAD_REQUEST)