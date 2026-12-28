from typing import Literal

from fastapi import APIRouter, Depends, Header
from pydantic import Field

from raizes.api.comum import Canal, Entrada, Simulacao, atual, paginacao
from raizes.application import pedidos
from raizes.domain.erros import exigir
from raizes.domain.regras import Status
from raizes.infrastructure.repositorio import VENDIDOS, Repo, engine

router = APIRouter()
EXEMPLO = {"canalPedido": "APP", "unidadeId": 1, "formaPagamento": "MOCK",
           "itens": [{"produtoId": 1, "quantidade": 2}]}
RESPOSTA = {201: {"content": {"application/json": {"example": {
    "id": 1, "canalPedido": "APP", "status": "PAGO", "totalCentavos": 3000,
    "pagamentos": [{"status": "APROVADO", "payload": {"gateway": "MOCK", "retorno": "APROVADO"}}]}}}}}


class Item(Entrada):
    produto_id: int
    quantidade: int = Field(gt=0, le=50)


class NovoPedido(Entrada):
    model_config = Entrada.model_config | {"json_schema_extra": {"examples": [EXEMPLO]}}
    unidade_id: int
    canal_pedido: Canal
    cliente_id: int | None = None
    itens: list[Item] = Field(min_length=1)
    forma_pagamento: Literal["MOCK"] = "MOCK"
    desconto_centavos: int = Field(0, ge=0)
    resgatar_pontos: int = Field(0, ge=0)
    simulacao: Simulacao = "APROVAR"


class Pagamento(Entrada):
    pedido_id: int
    simulacao: Simulacao = "APROVAR"


class MudancaStatus(Entrada):
    status: Literal["EM_PREPARO", "PRONTO", "ENTREGUE"]


class Cancelamento(Entrada):
    motivo: str = Field(min_length=3)


@router.post("/pedidos", status_code=201, tags=["pedidos"], responses=RESPOSTA)
def criar(d: NovoPedido, idempotency_key: str = Header(min_length=8), u=Depends(atual)):
    return pedidos.criar(u, d, idempotency_key)


@router.get("/pedidos", tags=["pedidos"])
def listar(canalPedido: Canal | None = None, status: Status | None = None,
           pg=Depends(paginacao), u=Depends(atual)):
    cliente = u["id"] if u["perfil"] == "CLIENTE" else None
    unidade = None if u["perfil"] in ("CLIENTE", "MATRIZ") else u["unidade_id"]
    with engine.begin() as c:
        return Repo(c).pagina("""SELECT id, unidade_id, cliente_id, canal, status, total_centavos, criado_em
            FROM pedido WHERE (CAST(:canal AS text) IS NULL OR canal=:canal)
            AND (CAST(:st AS text) IS NULL OR status=:st)
            AND (CAST(:cli AS bigint) IS NULL OR cliente_id=:cli)
            AND (CAST(:uni AS bigint) IS NULL OR unidade_id=:uni)""", "id DESC",
            canal=canalPedido, st=status.value if status else None, cli=cliente, uni=unidade, **pg)


@router.get("/pedidos/{pedido}", tags=["pedidos"])
def consultar(pedido: int, u=Depends(atual)):
    with engine.begin() as c:
        return pedidos.acessar(u, Repo(c).pedido(pedido))


@router.patch("/pedidos/{pedido}/status", tags=["pedidos"])
def status(pedido: int, d: MudancaStatus, u=Depends(atual)):
    return pedidos.mudar(u, pedido, Status(d.status))


@router.post("/pedidos/{pedido}/cancelamento", tags=["pedidos"])
def cancelar(pedido: int, d: Cancelamento, u=Depends(atual)):
    return pedidos.mudar(u, pedido, Status.CANCELADO, d.motivo)


@router.post("/pagamentos", tags=["pagamentos"])
def pagar(d: Pagamento, u=Depends(atual)):
    return pedidos.cobrar(u, d.pedido_id, d.simulacao)


@router.get("/pagamentos", tags=["pagamentos"])
def pagamentos(pedidoId: int, u=Depends(atual)):
    return consultar(pedidoId, u)["pagamentos"]


@router.get("/relatorios/vendas", tags=["relatorios"])
def relatorio(u=Depends(atual)):
    exigir(u, "MATRIZ")
    with engine.begin() as c:
        return Repo(c).todos(f"""SELECT u.regiao, u.id AS unidade_id, p.canal, COUNT(*) AS pedidos,
            SUM(p.total_centavos) AS total_centavos FROM pedido p JOIN unidade u ON u.id=p.unidade_id
            WHERE p.status IN {VENDIDOS} GROUP BY u.regiao, u.id, p.canal ORDER BY 1, 2, 3""")


@router.get("/auditoria", tags=["auditoria"])
def auditoria(pg=Depends(paginacao), u=Depends(atual)):
    exigir(u, "MATRIZ")
    with engine.begin() as c:
        return Repo(c).pagina("SELECT * FROM auditoria", "id DESC", **pg)
