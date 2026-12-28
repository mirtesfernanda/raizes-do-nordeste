import os

import psycopg
import pytest

URL = os.environ.get("DATABASE_URL", "").replace("+psycopg", "")


@pytest.fixture
def bd():
    if not URL:
        pytest.fail("Defina DATABASE_URL (veja o README)")
    with psycopg.connect(URL) as conexao:
        yield conexao
        conexao.rollback()


def novo(bd, sql):
    return bd.execute(sql + " RETURNING id").fetchone()[0]


def test_estoque_nao_fica_negativo(bd):
    u = novo(bd, "INSERT INTO unidade (nome, regiao, cozinha_completa) VALUES ('T','NE',true)")
    p = novo(bd, "INSERT INTO produto (nome) VALUES ('Cuscuz')")
    with pytest.raises(psycopg.errors.CheckViolation):
        bd.execute("INSERT INTO estoque VALUES (%s, %s, -1)", (u, p))


def test_auditoria_e_imutavel(bd):
    a = novo(bd, "INSERT INTO auditoria (acao, entidade) VALUES ('A','pedido')")
    with pytest.raises(psycopg.errors.RaiseException):
        bd.execute("DELETE FROM auditoria WHERE id = %s", (a,))
