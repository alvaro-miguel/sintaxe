from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import Plano, Assinatura
from .serializers import PlanoSerializer, AssinaturaSerializer
from .services import criar_plano, assinar_plano, cancelar_assinatura
from django.core.exceptions import ObjectDoesNotExist


class IsProfessor(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.tipo_usuario == 'PROFESSOR')


class IsAluno(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.tipo_usuario == 'ALUNO')


class PlanoViewSet(viewsets.ModelViewSet):
    queryset = Plano.active_objects.select_related('professor').all().order_by('-criado_em')
    serializer_class = PlanoSerializer

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsProfessor()]
        return [permissions.AllowAny()]

    def create(self, request, *args, **kwargs):
        professor_id = request.user.id
        nome_plano = request.data.get('nome_plano')
        valor = request.data.get('valor')
        num_redacoes = request.data.get('num_redacoes')

        try:
            plano = criar_plano(professor_id, nome_plano, valor, num_redacoes)
            return Response(PlanoSerializer(plano).data, status=status.HTTP_201_CREATED)
        except (ValueError, ObjectDoesNotExist) as e:
            return Response({'erro': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    def destroy(self, request, *args, **kwargs):
        plano = self.get_object()
        if plano.professor.id != request.user.id and not request.user.is_staff:
            return Response({'erro': 'Você não tem permissão para excluir este plano.'}, status=status.HTTP_403_FORBIDDEN)
        
        plano.delete()  
        return Response(status=status.HTTP_204_NO_CONTENT)


class AssinaturaViewSet(viewsets.ModelViewSet):
    serializer_class = AssinaturaSerializer
    permission_classes = [permissions.IsAuthenticated, IsAluno]

    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return Assinatura.active_objects.select_related('plano', 'aluno').all().order_by('-criado_em')
        return Assinatura.active_objects.filter(aluno=user).select_related('plano', 'aluno').order_by('-criado_em')

    def create(self, request, *args, **kwargs):
        aluno_id = request.user.id
        plano_id = request.data.get('plano') or request.data.get('plano_id')

        try:
            assinatura = assinar_plano(aluno_id, plano_id)
            return Response(AssinaturaSerializer(assinatura).data, status=status.HTTP_201_CREATED)
        except (ValueError, ObjectDoesNotExist) as e:
            return Response({'erro': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    def destroy(self, request, *args, **kwargs):
        assinatura = self.get_object()
        cancelar_assinatura(assinatura.id, request.user.id)
        return Response(status=status.HTTP_204_NO_CONTENT)
