import json
import os
from datetime import timedelta
from types import SimpleNamespace
from unittest.mock import patch

import httpx
from django.utils import timezone
from groq import NotFoundError
from rest_framework import status
from rest_framework.test import APITestCase

from core.models import Usuario
from marketplace.models import Assinatura, Plano

from .models import Avaliacao, Redacao, Tema


def itens(resposta):
    if isinstance(resposta.data, dict) and 'results' in resposta.data:
        return resposta.data['results']
    return resposta.data


class AvaliacaoAPITests(APITestCase):
    def setUp(self):
        ambiente = patch.dict(os.environ, {'CORRECAO_API_KEY': ''})
        ambiente.start()
        self.addCleanup(ambiente.stop)
        self.prof1 = Usuario.objects.create_user(
            username='prof1', password='SenhaForte123', email='prof1@x.com',
            nome='Prof 1', telefone='11999999991', tipo_usuario='PROFESSOR',
        )
        self.prof2 = Usuario.objects.create_user(
            username='prof2', password='SenhaForte123', email='prof2@x.com',
            nome='Prof 2', telefone='11999999992', tipo_usuario='PROFESSOR',
        )
        self.aluno1 = Usuario.objects.create_user(
            username='aluno1', password='SenhaForte123', email='aluno1@x.com',
            nome='Aluno 1', telefone='11999999993', tipo_usuario='ALUNO',
        )
        self.aluno2 = Usuario.objects.create_user(
            username='aluno2', password='SenhaForte123', email='aluno2@x.com',
            nome='Aluno 2', telefone='11999999994', tipo_usuario='ALUNO',
        )
        self.admin = Usuario.objects.create_superuser(
            username='admin', password='SenhaForte123', email='admin@x.com',
            nome='Admin', telefone='11999999995', tipo_usuario='PROFESSOR',
        )

        self.plano1 = Plano.objects.create(
            professor=self.prof1, valor=0, num_redacoes=2, nome_plano='Social 1',
        )
        self.plano2 = Plano.objects.create(
            professor=self.prof2, valor=10, num_redacoes=2, nome_plano='Pago 2',
        )
        self.assinatura1 = Assinatura.objects.create(plano=self.plano1, aluno=self.aluno1)
        self.assinatura2 = Assinatura.objects.create(plano=self.plano2, aluno=self.aluno2)

        self.tema1 = Tema.objects.create(
            professor=self.prof1, titulo='Tema 1',
            data_entrega=timezone.now() + timedelta(days=7),
        )
        self.tema2 = Tema.objects.create(
            professor=self.prof1, titulo='Tema 2',
            data_entrega=timezone.now() + timedelta(days=7),
        )
        self.tema_sem_prazo = Tema.objects.create(
            professor=self.prof1, titulo='Sem prazo',
        )

        self.redacao1 = Redacao.objects.create(
            aluno=self.aluno1, tema=self.tema1, assinatura=self.assinatura1,
            texto_redacao='Texto inicial.',
        )

    def _submeter(self, aluno, tema, assinatura, texto='Texto valido.'):
        self.client.force_authenticate(aluno)
        return self.client.post('/api/redacoes/', {
            'tema': tema.id,
            'texto_redacao': texto,
            'assinatura': assinatura.id,
        }, format='json')

    def _processar_ia(self, aderencia='adequada', **campos):
        dados = {
            'aderencia_tematica': aderencia,
            'c1': 160, 'c2': 120, 'c3': 160, 'c4': 160, 'c5': 120,
            'feedback_IA': 'Avaliação de teste.',
            **campos,
        }
        completion = SimpleNamespace(choices=[
            SimpleNamespace(message=SimpleNamespace(content=json.dumps(dados))),
        ])
        self.client.force_authenticate(self.admin)
        with patch.dict(os.environ, {'CORRECAO_API_KEY': 'teste'}), patch('avaliacao.services.Groq') as groq:
            groq.return_value.chat.completions.create.return_value = completion
            return self.client.post(f'/api/redacoes/{self.redacao1.id}/processar_ia/')

    # ---------- Temas ----------

    def test_aluno_nao_cria_tema(self):
        self.client.force_authenticate(self.aluno1)
        resposta = self.client.post('/api/temas/', {'titulo': 'X'}, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_403_FORBIDDEN)

    def test_professor_cria_tema_com_proprio_id(self):
        self.client.force_authenticate(self.prof1)
        resposta = self.client.post('/api/temas/', {
            'titulo': 'Novo tema',
            'data_entrega': (timezone.now() + timedelta(days=10)).isoformat(),
        }, format='json')

        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        self.assertEqual(resposta.data['professor'], self.prof1.id)

    def test_professor_nao_altera_tema_de_outro(self):
        self.client.force_authenticate(self.prof2)
        resposta = self.client.patch(
            f'/api/temas/{self.tema1.id}/', {'titulo': 'Invadido'}, format='json',
        )
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)

        resposta = self.client.delete(f'/api/temas/{self.tema1.id}/')
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)

    def test_professor_lista_apenas_proprios_temas(self):
        self.client.force_authenticate(self.prof2)
        resposta = self.client.get('/api/temas/')
        self.assertEqual(len(itens(resposta)), 0)

        self.client.force_authenticate(self.prof1)
        resposta = self.client.get('/api/temas/')
        self.assertEqual(len(itens(resposta)), 3)

    # ---------- Redações ----------

    def test_submissao_com_campo_assinatura(self):
        resposta = self._submeter(self.aluno1, self.tema2, self.assinatura1)

        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        self.assertEqual(resposta.data['aluno'], self.aluno1.id)
        self.assertEqual(resposta.data['status'], 'ENVIADA')
        self.assertEqual(resposta.data['status_label'], 'Aguardando avaliação')
        self.assertIsNone(resposta.data['avaliacao'])

    def test_submissao_sem_assinatura_retorna_400(self):
        self.client.force_authenticate(self.aluno1)
        resposta = self.client.post('/api/redacoes/', {
            'tema': self.tema2.id,
            'texto_redacao': 'Texto valido.',
        }, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)

    def test_aluno_nao_usa_assinatura_de_outro(self):
        resposta = self._submeter(self.aluno2, self.tema2, self.assinatura1)
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)

    def test_tema_sem_data_entrega_permite_submissao(self):
        resposta = self._submeter(self.aluno1, self.tema_sem_prazo, self.assinatura1)
        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)

    def test_saldo_esgotado_bloqueia_nova_redacao(self):
        plano_unico = Plano.objects.create(
            professor=self.prof1, valor=0, num_redacoes=1, nome_plano='Unitário',
        )
        assinatura_unica = Assinatura.objects.create(plano=plano_unico, aluno=self.aluno1)

        resposta = self._submeter(self.aluno1, self.tema1, assinatura_unica)
        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)

        resposta = self._submeter(self.aluno1, self.tema2, assinatura_unica)
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)

    def test_aluno_nao_ve_redacao_de_outro(self):
        self.client.force_authenticate(self.aluno2)

        resposta = self.client.get('/api/redacoes/')
        self.assertEqual(len(itens(resposta)), 0)

        resposta = self.client.get(f'/api/redacoes/{self.redacao1.id}/')
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)

        resposta = self.client.delete(f'/api/redacoes/{self.redacao1.id}/')
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)

    def test_professor_ve_apenas_redacoes_do_proprio_plano(self):
        self.client.force_authenticate(self.prof1)
        resposta = self.client.get('/api/redacoes/')
        self.assertEqual(len(itens(resposta)), 1)

        self.client.force_authenticate(self.prof2)
        resposta = self.client.get('/api/redacoes/')
        self.assertEqual(len(itens(resposta)), 0)

    def test_aluno_nao_pode_patch_na_redacao(self):
        self.client.force_authenticate(self.aluno1)
        resposta = self.client.patch(
            f'/api/redacoes/{self.redacao1.id}/',
            {'status': 'NOTA_ACURADA'}, format='json',
        )
        self.assertEqual(resposta.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

        self.redacao1.refresh_from_db()
        self.assertEqual(self.redacao1.status, 'ENVIADA')

    # ---------- IA ----------

    def test_processar_ia_cria_avaliacao_provisoria(self):
        resposta = self._processar_ia()

        self.assertEqual(resposta.status_code, status.HTTP_202_ACCEPTED)
        self.assertEqual(resposta.data['nota_final'], 720)

        self.redacao1.refresh_from_db()
        self.assertEqual(self.redacao1.status, 'NOTA_PROVISORIA')
        self.assertTrue(Avaliacao.objects.filter(redacao=self.redacao1).exists())

    def test_processar_ia_inexistente_retorna_404(self):
        self.client.force_authenticate(self.admin)
        resposta = self.client.post('/api/redacoes/999999/processar_ia/')
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)

    def test_fuga_total_zera_nota_e_competencias(self):
        resposta = self._processar_ia('fuga_total')
        self.assertEqual(resposta.status_code, status.HTTP_202_ACCEPTED)
        for campo in ('nota_final', 'c1', 'c2', 'c3', 'c4', 'c5'):
            self.assertEqual(resposta.data[campo], 0)

    def test_tangenciamento_limita_competencias_2_3_e_5(self):
        resposta = self._processar_ia('tangenciamento', c3=0)
        self.assertEqual(resposta.status_code, status.HTTP_202_ACCEPTED)
        self.assertEqual(resposta.data['nota_final'], 400)
        self.assertEqual([resposta.data[c] for c in ('c2', 'c3', 'c5')], [40, 0, 40])

    def test_resposta_ia_invalida_nao_cria_avaliacao(self):
        resposta = self._processar_ia(c1=140)
        self.assertEqual(resposta.status_code, status.HTTP_503_SERVICE_UNAVAILABLE)
        self.assertFalse(Avaliacao.objects.filter(redacao=self.redacao1).exists())

    def test_reenvio_com_erro_da_groq_oculta_nota_anterior(self):
        self.assertEqual(self._processar_ia().status_code, status.HTTP_202_ACCEPTED)
        requisicao = httpx.Request('POST', 'https://api.groq.com/openai/v1/chat/completions')
        erro = NotFoundError(
            'Modelo não encontrado',
            response=httpx.Response(404, request=requisicao),
            body=None,
        )
        with patch.dict(os.environ, {'CORRECAO_API_KEY': 'teste'}), patch('avaliacao.services.Groq') as groq:
            groq.return_value.chat.completions.create.side_effect = erro
            resposta = self._submeter(self.aluno1, self.tema1, self.assinatura1, texto='Novo texto.')

        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        self.assertEqual(resposta.data['status'], 'ENVIADA')
        self.assertIsNone(resposta.data['avaliacao'])
        self.assertFalse(Avaliacao.active_objects.filter(redacao=self.redacao1).exists())

    # ---------- Revisão humana ----------

    def test_revisar_nota_calcula_nota_final(self):
        self._processar_ia()

        self.client.force_authenticate(self.prof1)
        resposta = self.client.post(f'/api/redacoes/{self.redacao1.id}/revisar_nota/', {
            'c1': 200, 'c2': 160, 'c3': 200, 'c4': 200, 'c5': 120,
            'feedback_professor': 'Bom texto.',
        }, format='json')

        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data['nota_final'], 880)

        self.redacao1.refresh_from_db()
        self.assertEqual(self.redacao1.status, 'NOTA_ACURADA')

    def test_revisar_nota_sem_avaliacao_previa_retorna_404(self):
        self.client.force_authenticate(self.prof1)
        resposta = self.client.post(f'/api/redacoes/{self.redacao1.id}/revisar_nota/', {
            'c1': 200, 'c2': 160, 'c3': 200, 'c4': 200, 'c5': 120,
        }, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)

    def test_revisar_nota_invalida_retorna_400(self):
        self._processar_ia()
        self.client.force_authenticate(self.prof1)

        for nota in (130, 999, -40):
            resposta = self.client.post(f'/api/redacoes/{self.redacao1.id}/revisar_nota/', {
                'c1': nota, 'c2': 160, 'c3': 200, 'c4': 200, 'c5': 120,
            }, format='json')
            self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST, nota)

    def test_revisar_nota_sem_todas_competencias_retorna_400(self):
        self._processar_ia()
        self.client.force_authenticate(self.prof1)

        resposta = self.client.post(f'/api/redacoes/{self.redacao1.id}/revisar_nota/', {
            'c1': 200, 'c2': 160,
        }, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)

    def test_professor_errado_nao_revisa(self):
        self._processar_ia()
        self.client.force_authenticate(self.prof2)

        resposta = self.client.post(f'/api/redacoes/{self.redacao1.id}/revisar_nota/', {
            'c1': 200, 'c2': 160, 'c3': 200, 'c4': 200, 'c5': 120,
        }, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)

    # ---------- Avaliações ----------

    def test_escopo_de_avaliacoes_por_perfil(self):
        self._processar_ia()

        self.client.force_authenticate(self.aluno1)
        self.assertEqual(len(itens(self.client.get('/api/avaliacoes/'))), 1)

        self.client.force_authenticate(self.aluno2)
        self.assertEqual(len(itens(self.client.get('/api/avaliacoes/'))), 0)

        self.client.force_authenticate(self.prof1)
        self.assertEqual(len(itens(self.client.get('/api/avaliacoes/'))), 1)

        self.client.force_authenticate(self.prof2)
        self.assertEqual(len(itens(self.client.get('/api/avaliacoes/'))), 0)
