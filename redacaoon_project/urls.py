from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from core.views import UsuarioViewSet
from marketplace.views import PlanoViewSet, AssinaturaViewSet
from avaliacao.views import TemaViewSet, RedacaoViewSet, AvaliacaoViewSet

router = DefaultRouter()
router.register(r'usuarios', UsuarioViewSet, basename='usuario')
router.register(r'planos', PlanoViewSet, basename='plano')
router.register(r'assinaturas', AssinaturaViewSet, basename='assinatura')
router.register(r'temas', TemaViewSet, basename='tema')
router.register(r'redacoes', RedacaoViewSet, basename='redacao')
router.register(r'avaliacoes', AvaliacaoViewSet, basename='avaliacao')

urlpatterns = [
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),      
    path('api/', include(router.urls)),
]