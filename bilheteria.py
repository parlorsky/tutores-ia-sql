"""Quatro consultas que rodam, mas dão respostas erradas."""
import argparse
import sqlite3
from contextlib import closing
from typing import NamedTuple


class Caso(NamedTuple):
    objetivo: str
    tentativa: str
    referencia: str
    mudanca: str
    dados_novos: str
    pista: str


BASE = """
CREATE TABLE comanda(id INTEGER PRIMARY KEY, abertura TEXT NOT NULL, cupom TEXT);
CREATE TABLE item(id INTEGER PRIMARY KEY, comanda_id INTEGER REFERENCES comanda, valor INTEGER NOT NULL);
CREATE TABLE pagamento(id INTEGER PRIMARY KEY, comanda_id INTEGER REFERENCES comanda, valor INTEGER NOT NULL);
INSERT INTO comanda VALUES
  (1,'2026-06-30 23:59:59',NULL),
  (2,'2026-07-01 00:00:00','MILHO'),
  (3,'2026-06-01 00:00:00',''),
  (4,'2026-05-31 23:59:59',NULL);
INSERT INTO item VALUES (11,1,700),(12,1,700),(13,2,300),(14,3,400),(15,4,800);
INSERT INTO pagamento VALUES (21,1,700),(22,1,700),(23,2,300),(24,4,800);
"""

CASOS = {
    "cupom": Caso(
        "Liste em ordem os IDs com cupom desconhecido (NULL). Texto vazio significa sem cupom.",
        "SELECT id FROM comanda WHERE cupom = NULL ORDER BY id",
        "SELECT id FROM comanda WHERE cupom IS NULL ORDER BY id",
        "A comanda 1 passou a ter cupom vazio. A comanda 2 agora tem cupom desconhecido.",
        "UPDATE comanda SET cupom='' WHERE id=1; UPDATE comanda SET cupom=NULL WHERE id=2;",
        "A comparação com = NULL não produz verdadeiro. O WHERE descarta o resultado desconhecido.",
    ),
    "junho": Caso(
        "Liste em ordem os IDs das comandas abertas em junho de 2026. Horários locais no mesmo fuso.",
        """SELECT id FROM comanda
WHERE abertura BETWEEN '2026-06-01 00:00:00' AND '2026-07-01 00:00:00'
ORDER BY id""",
        """SELECT id FROM comanda
WHERE abertura >= '2026-06-01 00:00:00' AND abertura < '2026-07-01 00:00:00'
ORDER BY id""",
        "A comanda 2 abriu um segundo antes. A comanda 1 abriu um segundo depois.",
        """UPDATE comanda SET abertura='2026-06-30 23:59:59' WHERE id=2;
UPDATE comanda SET abertura='2026-07-01 00:00:00' WHERE id=1;""",
        "BETWEEN inclui as duas pontas. Quem abriu à meia-noite de 1º de julho pertence a julho.",
    ),
    "pix": Caso(
        "Some todos os pagamentos da comanda 1 em centavos. Cada ID registra um Pix diferente.",
        "SELECT SUM(DISTINCT valor) FROM pagamento WHERE comanda_id=1",
        "SELECT SUM(valor) FROM pagamento WHERE comanda_id=1",
        "O Pix 22 foi corrigido para 600 centavos. O restante ficou em aberto.",
        "UPDATE pagamento SET valor=600 WHERE id=22;",
        "DISTINCT elimina valores iguais. Com valores diferentes, o erro fica escondido.",
    ),
    "caixa": Caso(
        "Para cada comanda, mostre ID, total dos itens e total pago em centavos, em ordem de ID. Use zero se faltar um total.",
        """SELECT c.id, SUM(i.valor), COALESCE(SUM(p.valor),0)
FROM comanda c
JOIN item i ON i.comanda_id=c.id
LEFT JOIN pagamento p ON p.comanda_id=c.id
GROUP BY c.id ORDER BY c.id""",
        """WITH itens AS (
  SELECT comanda_id, SUM(valor) AS total FROM item GROUP BY comanda_id
), pagos AS (
  SELECT comanda_id, SUM(valor) AS total FROM pagamento GROUP BY comanda_id
)
SELECT c.id, COALESCE(i.total,0), COALESCE(p.total,0)
FROM comanda c
LEFT JOIN itens i ON i.comanda_id=c.id
LEFT JOIN pagos p ON p.comanda_id=c.id
ORDER BY c.id""",
        "Entrou um item de 300 na comanda 1 e foi aberta a comanda 5 sem itens nem pagamentos.",
        """INSERT INTO item VALUES (16,1,300);
INSERT INTO comanda VALUES (5,'2026-07-01 00:01:00',NULL);""",
        "Cada item encontra cada Pix da mesma comanda. Some cada lado antes de juntar. Preserve as comandas vazias.",
    ),
}


def calcular(nome, mudar=False):
    caso = CASOS[nome]
    with closing(sqlite3.connect(":memory:")) as banco:
        banco.execute("PRAGMA foreign_keys=ON")
        banco.executescript(BASE)
        if mudar:
            banco.executescript(caso.dados_novos)
        banco.execute("PRAGMA query_only=ON")
        return (banco.execute(caso.tentativa).fetchall(),
                banco.execute(caso.referencia).fetchall())


def pergunta(nome):
    caso = CASOS[nome]
    return f"""Estou estudando SQL com SQLite. Sei usar SELECT e quero entender meu erro.
{caso.objetivo}
{BASE.strip()}
Minha tentativa
{caso.tentativa}
Sem executar código nem dar a solução, faça uma pergunta que me ajude a prever o resultado. Espere minha resposta."""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("caso", choices=CASOS)
    parser.add_argument("etapa", choices=("pergunta", "mudanca", "conferir"))
    args = parser.parse_args()
    caso = CASOS[args.caso]
    if args.etapa == "pergunta":
        print(pergunta(args.caso))
    elif args.etapa == "mudanca":
        print(caso.mudanca, "O objetivo continua o mesmo. Confira minha nova previsão e explique onde acertei ou errei.")
        print(caso.dados_novos)
    else:
        for mudar in (False, True):
            print(caso.mudanca if mudar else caso.objetivo)
            tentativa, referencia = calcular(args.caso, mudar)
            print("Tentativa →", tentativa)
            print("Referência →", referencia)
        print(caso.pista)
        print(caso.referencia)


if __name__ == "__main__":
    main()
