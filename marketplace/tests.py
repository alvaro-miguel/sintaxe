from rest_framework import status
from rest_framework.test import APITestCase

from core.models import Usuario

from .models import Assinatura, Plano


def itens(resposta):
    if isinstance(resposta.data, dict) and 'results' in resposta.data:
        return resposta.data['results']
    return resposta.data


class MarketplaceAPITests(APITestCase):
    def setUp(self):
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
        self.staff = Usuario.objects.create_superuser(
            username='staff', password='SenhaForte123', email='staff@x.com',
            nome='Staff', telefone='11999999995', tipo_usuario='PROFESSOR',
        )

        self.plano1 = Plano.objects.create(
            professor=self.prof1, valor=0, num_redacoes=2, nome_plano='Social',
        )
        self.plano2 = Plano.objects.create(
            professor=self.prof2, valor=50, num_redacoes=5, nome_plano='Pago',
        )
        self.assinatura1 = Assinatura.objects.create(plano=self.plano1, aluno=self.aluno1)

    def test_vitrine_publica_lista_planos(self):
        resposta = self.client.get('/api/planos/')
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(len(itens(resposta)), 2)

    def test_professor_cria_plano(self):
        self.client.force_authenticate(self.prof1)
        resposta = self.client.post('/api/planos/', {
            'nome_plano': 'Novo', 'valor': '25.00', 'num_redacoes': 10,
        }, format='json')

        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        self.assertEqual(resposta.data['professor'], self.prof1.id)

    def test_aluno_nao_cria_plano(self):
        self.client.force_authenticate(self.aluno1)
        resposta = self.client.post('/api/planos/', {
            'nome_plano': 'X', 'valor': '10.00', 'num_redacoes': 1,
        }, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_403_FORBIDDEN)

    def test_plano_invalido_retorna_400(self):
        self.client.force_authenticate(self.prof1)

        for payload in (
            {'nome_plano': 'X', 'valor': 'abc', 'num_redacoes': 1},
            {'nome_plano': 'X', 'valor': '-1.00', 'num_redacoes': 1},
            {'nome_plano': 'X', 'valor': '10.00', 'num_redacoes': 0},
            {'nome_plano': '', 'valor': '10.00', 'num_redacoes': 1},
        ):
            resposta = self.client.post('/api/planos/', payload, format='json')
            self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST, payload)

    def test_professor_nao_edita_plano_de_outro(self):
        self.client.force_authenticate(self.prof2)
        resposta = self.client.patch(
            f'/api/planos/{self.plano1.id}/', {'valor': '999.00'}, format='json',
        )
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)

        self.plano1.refresh_from_db()
        self.assertEqual(self.plano1.valor, 0)

    def test_professor_edita_proprio_plano(self):
        self.client.force_authenticate(self.prof2)
        resposta = self.client.patch(
            f'/api/planos/{self.plano2.id}/', {'valor': '75.00'}, format='json',
        )
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)

    def test_professor_nao_exclui_plano_de_outro(self):
        self.client.force_authenticate(self.prof2)
        resposta = self.client.delete(f'/api/planos/{self.plano1.id}/')
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)

    def test_aluno_assina_plano(self):
        self.client.force_authenticate(self.aluno2)
        resposta = self.client.post(
            '/api/assinaturas/', {'plano': self.plano1.id}, format='json',
        )
        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        self.assertEqual(resposta.data['aluno'], self.aluno2.id)

    def test_assinatura_duplicada_retorna_400(self):
        self.client.force_authenticate(self.aluno1)
        resposta = self.client.post(
            '/api/assinaturas/', {'plano': self.plano1.id}, format='json',
        )
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)

    def test_aluno_ve_apenas_propria_assinatura(self):
        self.client.force_authenticate(self.aluno2)
        resposta = self.client.get('/api/assinaturas/')
        self.assertEqual(len(itens(resposta)), 0)

        resposta = self.client.get(f'/api/assinaturas/{self.assinatura1.id}/')
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)

    def test_professor_ve_assinaturas_do_proprio_plano(self):
        self.client.force_authenticate(self.prof1)
        resposta = self.client.get('/api/assinaturas/')
        self.assertEqual(len(itens(resposta)), 1)

        self.client.force_authenticate(self.prof2)
        resposta = self.client.get('/api/assinaturas/')
        self.assertEqual(len(itens(resposta)), 0)

    def test_staff_ve_todas_assinaturas(self):
        self.client.force_authenticate(self.staff)
        resposta = self.client.get('/api/assinaturas/')
        self.assertEqual(len(itens(resposta)), 1)

    def test_aluno_cancela_propria_assinatura(self):
        self.client.force_authenticate(self.aluno1)
        resposta = self.client.delete(f'/api/assinaturas/{self.assinatura1.id}/')

        self.assertEqual(resposta.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Assinatura.active_objects.filter(id=self.assinatura1.id).exists())

    def test_aluno_nao_cancela_assinatura_de_outro(self):
        self.client.force_authenticate(self.aluno2)
        resposta = self.client.delete(f'/api/assinaturas/{self.assinatura1.id}/')
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)
