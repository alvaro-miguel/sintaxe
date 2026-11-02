from rest_framework import status
from rest_framework.test import APITestCase

from .models import Usuario


def itens(resposta):
    if isinstance(resposta.data, dict) and 'results' in resposta.data:
        return resposta.data['results']
    return resposta.data


class UsuarioAPITests(APITestCase):
    def setUp(self):
        self.aluno = Usuario.objects.create_user(
            username='aluno', password='SenhaForte123', email='aluno@x.com',
            nome='Aluno', telefone='11999999991', tipo_usuario='ALUNO',
        )
        self.outro = Usuario.objects.create_user(
            username='outro', password='SenhaForte123', email='outro@x.com',
            nome='Outro', telefone='11999999992', tipo_usuario='ALUNO',
        )
        self.staff = Usuario.objects.create_superuser(
            username='staff', password='SenhaForte123', email='staff@x.com',
            nome='Staff', telefone='11999999993', tipo_usuario='PROFESSOR',
        )

    def test_cadastro_publico_cria_usuario_com_senha_hasheada(self):
        resposta = self.client.post('/api/usuarios/', {
            'username': 'novo', 'nome': 'Novo', 'email': 'novo@x.com',
            'telefone': '11999999990', 'tipo_usuario': 'ALUNO',
            'password': 'SenhaForte123',
        }, format='json')

        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        self.assertNotIn('password', resposta.data)

        novo = Usuario.objects.get(username='novo')
        self.assertTrue(novo.check_password('SenhaForte123'))

    def test_cadastro_com_tipo_invalido_retorna_400(self):
        resposta = self.client.post('/api/usuarios/', {
            'username': 'novo', 'nome': 'Novo', 'email': 'novo@x.com',
            'telefone': '11999999990', 'tipo_usuario': 'ADMIN',
            'password': 'SenhaForte123',
        }, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)

    def test_me_retorna_usuario_logado(self):
        self.client.force_authenticate(self.aluno)
        resposta = self.client.get('/api/usuarios/me/')

        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data['id'], self.aluno.id)
        self.assertEqual(resposta.data['tipo_usuario'], 'ALUNO')
        self.assertTrue(resposta.data['is_aluno'])

    def test_aluno_nao_acessa_outro_usuario(self):
        self.client.force_authenticate(self.aluno)
        resposta = self.client.get(f'/api/usuarios/{self.outro.id}/')
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)

    def test_aluno_nao_altera_outro_usuario(self):
        self.client.force_authenticate(self.aluno)
        resposta = self.client.patch(
            f'/api/usuarios/{self.outro.id}/', {'nome': 'Invadido'}, format='json',
        )
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)

        self.outro.refresh_from_db()
        self.assertEqual(self.outro.nome, 'Outro')

    def test_aluno_nao_promove_a_professor(self):
        self.client.force_authenticate(self.aluno)
        resposta = self.client.patch(
            f'/api/usuarios/{self.aluno.id}/', {'tipo_usuario': 'PROFESSOR'}, format='json',
        )
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)

        self.aluno.refresh_from_db()
        self.assertEqual(self.aluno.tipo_usuario, 'ALUNO')

    def test_atualizar_senha_propria_gera_hash(self):
        self.client.force_authenticate(self.aluno)
        resposta = self.client.patch(
            f'/api/usuarios/{self.aluno.id}/', {'password': 'NovaSenhaForte123'}, format='json',
        )
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)

        self.aluno.refresh_from_db()
        self.assertTrue(self.aluno.password.startswith('pbkdf2'))
        self.assertTrue(self.aluno.check_password('NovaSenhaForte123'))

    def test_aluno_nao_altera_senha_de_outro(self):
        self.client.force_authenticate(self.aluno)
        resposta = self.client.post(
            f'/api/usuarios/{self.outro.id}/alterar_senha/',
            {'nova_senha': 'NovaSenhaForte123'}, format='json',
        )
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)

        self.outro.refresh_from_db()
        self.assertTrue(self.outro.check_password('SenhaForte123'))

    def test_listagem_aluno_retorna_apenas_a_si_mesmo(self):
        self.client.force_authenticate(self.aluno)
        resposta = self.client.get('/api/usuarios/')

        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(len(itens(resposta)), 1)
        self.assertEqual(itens(resposta)[0]['id'], self.aluno.id)

    def test_staff_lista_todos_e_filtra_por_tipo(self):
        self.client.force_authenticate(self.staff)
        resposta = self.client.get('/api/usuarios/')

        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(len(itens(resposta)), 3)

        resposta = self.client.get('/api/usuarios/?tipo_usuario=ALUNO')
        self.assertEqual(len(itens(resposta)), 2)

    def test_destroy_propria_conta_faz_soft_delete(self):
        self.client.force_authenticate(self.aluno)
        resposta = self.client.delete(f'/api/usuarios/{self.aluno.id}/')

        self.assertEqual(resposta.status_code, status.HTTP_204_NO_CONTENT)
        self.aluno.refresh_from_db()
        self.assertFalse(self.aluno.ativo)
        self.assertTrue(self.aluno.username.startswith('del_'))
