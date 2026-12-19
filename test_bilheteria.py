import unittest

from bilheteria import CASOS, calcular, pergunta


class TesteBilheteria(unittest.TestCase):
    def test_cupom_vazio_nao_e_nulo(self):
        self.assertEqual(calcular("cupom"), ([], [(1,), (4,)]))
        self.assertEqual(calcular("cupom", True), ([], [(2,), (4,)]))

    def test_virada_do_mes(self):
        self.assertEqual(calcular("junho"), ([(1,), (2,), (3,)], [(1,), (3,)]))
        self.assertEqual(calcular("junho", True), ([(1,), (2,), (3,)], [(2,), (3,)]))

    def test_coincidencia_nao_prova_correcao(self):
        self.assertEqual(calcular("pix", True), ([(1300,)], [(1300,)]))
        self.assertEqual(calcular("pix"), ([(700,)], [(1400,)]))

    def test_totais_por_comanda(self):
        outras = [(2, 300, 300), (3, 400, 0), (4, 800, 800)]
        self.assertEqual(calcular("caixa"), (
            [(1, 2800, 2800)] + outras, [(1, 1400, 1400)] + outras))
        self.assertEqual(calcular("caixa", True), (
            [(1, 3400, 4200)] + outras, [(1, 1700, 1400)] + outras + [(5, 0, 0)]))

    def test_sem_gabarito_na_pergunta(self):
        for nome, caso in CASOS.items():
            with self.subTest(nome=nome):
                self.assertIn(caso.tentativa, pergunta(nome))
                self.assertNotIn(caso.referencia, pergunta(nome))
                self.assertNotIn(caso.dados_novos, pergunta(nome))

    def test_so_casos_conhecidos(self):
        with self.assertRaises(KeyError):
            calcular("SELECT 1")
