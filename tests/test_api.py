import uuid

import pytest
from fastapi.testclient import TestClient

from raizes.api.main import app
from scripts.semear import semear

http = TestClient(app)
SENHA = "senha-de-teste"


@pytest.fixture
def d():
    return semear(SENHA)


def token(d, perfil):
    r = http.post("/auth/login", json={"email": d["emails"][perfil], "senha": SENHA})
    return {"Authorization": f"Bearer {r.json()['accessToken']}"}


def pedir(d, simulacao="APROVAR", quantidade=1, chave=None, produto=None):
    cabecalho = token(d, "CLIENTE") | {"Idempotency-Key": chave or str(uuid.uuid4())}
    return http.post("/pedidos", headers=cabecalho, json={
        "unidadeId": d["unidade"], "canalPedido": "APP", "simulacao": simulacao,
        "itens": [{"produtoId": produto or d["produto"], "quantidade": quantidade}]})


@pytest.mark.parametrize("simulacao,esperado", [
    ("APROVAR", "PAGO"), ("NEGAR", "PAGAMENTO_NEGADO"), ("FALHAR", "AGUARDANDO_PAGAMENTO")])
def test_pagamento(d, simulacao, esperado):
    r = pedir(d, simulacao)
    assert r.status_code == 201 and r.json()["status"] == esperado


@pytest.mark.parametrize("extra,status,codigo", [
    ({"quantidade": 11}, 409, "ESTOQUE_INSUFICIENTE"), ({"produto": 999999}, 404, "NAO_ENCONTRADO"),
    ({"quantidade": "x"}, 422, "VALIDACAO")])
def test_erros_padronizados(d, extra, status, codigo):
    r = pedir(d, **extra)
    assert r.status_code == status and r.json()["error"] == codigo and r.json()["path"] == "/pedidos"


def test_idempotencia(d):
    chave = str(uuid.uuid4())
    assert pedir(d, chave=chave).json()["id"] == pedir(d, chave=chave).json()["id"]


def test_autorizacao(d):
    assert http.get("/pedidos").status_code == 401
    assert http.get("/usuarios", headers=token(d, "CLIENTE")).status_code == 403


def test_filtro_por_canal(d):
    pedir(d)
    r = http.get("/pedidos?canalPedido=TOTEM", headers=token(d, "CLIENTE")).json()
    assert r["total"] == 0


def test_fluxo_de_status(d):
    url = f"/pedidos/{pedir(d).json()['id']}/status"
    for novo in ("EM_PREPARO", "PRONTO", "ENTREGUE"):
        assert http.patch(url, headers=token(d, "COZINHA"), json={"status": novo}).status_code == 200


def test_cancelamento_auditado(d):
    pid = pedir(d).json()["id"]
    r = http.post(f"/pedidos/{pid}/cancelamento", headers=token(d, "GERENTE"), json={"motivo": "Desistência"})
    assert r.json()["status"] == "CANCELADO"
    log = http.get("/auditoria", headers=token(d, "MATRIZ")).json()["items"]
    assert any(a["acao"] == "CANCELAMENTO" and a["entidadeId"] == pid for a in log)


def test_anonimizacao(d):
    assert http.delete("/usuarios/me", headers=token(d, "CLIENTE")).status_code == 204
    r = http.post("/auth/login", json={"email": d["emails"]["CLIENTE"], "senha": SENHA})
    assert r.status_code == 401
