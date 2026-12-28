from typing import Literal

from fastapi import APIRouter, Depends
from pydantic import Field

from raizes.api.comum import Entrada, atual, paginacao
from raizes.application.pedidos import vendavel
from raizes.domain.erros import EstoqueInsuficiente, NaoEncontrado, exigir
from raizes.infrastructure.repositorio import Repo, engine

router = APIRouter()


class Unidade(Entrada):
    nome: str
    regiao: str
    cozinha_completa: bool


class Produto(Entrada):
    nome: str
    requer_cozinha_completa: bool = False


class ItemMenu(Entrada):
    preco_centavos: int = Field(ge=0)
    disponivel: bool = True
    variacao_regional: str | None = None
    mes_inicio: int | None = Field(None, ge=1, le=12)
    mes_fim: int | None = Field(None, ge=1, le=12)


class Movimento(Entrada):
    unidade_id: int
    produto_id: int
    tipo: Literal["ENTRADA", "SAIDA"]
    quantidade: int = Field(gt=0)


@router.get("/unidades", tags=["unidades"])
def unidades(pg=Depends(paginacao)):
    with engine.begin() as c:
        return Repo(c).pagina("SELECT * FROM unidade", "id", **pg)


@router.post("/unidades", status_code=201, tags=["unidades"])
def nova_unidade(d: Unidade, u=Depends(atual)):
    exigir(u, "MATRIZ")
    with engine.begin() as c:
        return dict(Repo(c).um("""INSERT INTO unidade (nome, regiao, cozinha_completa)
            VALUES (:nome,:regiao,:cozinha_completa) RETURNING *""", **d.model_dump()))


@router.get("/produtos", tags=["produtos"])
def produtos(pg=Depends(paginacao)):
    with engine.begin() as c:
        return Repo(c).pagina("SELECT * FROM produto", "id", **pg)


@router.post("/produtos", status_code=201, tags=["produtos"])
def novo_produto(d: Produto, u=Depends(atual)):
    exigir(u, "MATRIZ")
    with engine.begin() as c:
        return dict(Repo(c).um("""INSERT INTO produto (nome, requer_cozinha_completa)
            VALUES (:nome,:requer_cozinha_completa) RETURNING *""", **d.model_dump()))


@router.get("/unidades/{unidade}/cardapio", tags=["unidades"])
def cardapio(unidade: int):
    with engine.begin() as c:
        repo = Repo(c)
        if not repo.existe("unidade", unidade):
            raise NaoEncontrado("Unidade não encontrada")
        linhas = repo.cardapio(unidade)
    campos = ("produto_id", "nome", "preco_centavos", "variacao_regional")
    return [{k: l[k] for k in campos} for l in linhas if l["saldo"] > 0 and vendavel(l)]


@router.put("/unidades/{unidade}/cardapio/{produto}", tags=["unidades"])
def definir_item(unidade: int, produto: int, d: ItemMenu, u=Depends(atual)):
    exigir(u, "GERENTE", "MATRIZ", unidade=unidade)
    with engine.begin() as c:
        repo = Repo(c)
        repo.q("""INSERT INTO cardapio_item (unidade_id, produto_id, preco_centavos, disponivel,
            variacao_regional, mes_inicio, mes_fim) VALUES (:u,:p,:preco_centavos,:disponivel,
            :variacao_regional,:mes_inicio,:mes_fim) ON CONFLICT (unidade_id, produto_id) DO UPDATE SET
            preco_centavos=:preco_centavos, disponivel=:disponivel, variacao_regional=:variacao_regional,
            mes_inicio=:mes_inicio, mes_fim=:mes_fim""", u=unidade, p=produto, **d.model_dump())
        repo.auditar(u["id"], "ALTERACAO_CARDAPIO", "produto", produto, unidade=unidade)
    return d


@router.get("/estoque", tags=["estoque"])
def saldo(unidadeId: int, pg=Depends(paginacao), u=Depends(atual)):
    exigir(u, "ATENDENTE", "COZINHA", "GERENTE", "MATRIZ", unidade=unidadeId)
    with engine.begin() as c:
        return Repo(c).pagina("SELECT * FROM estoque WHERE unidade_id=:u", "produto_id", u=unidadeId, **pg)


@router.post("/estoque/movimentacoes", status_code=201, tags=["estoque"])
def movimentar(d: Movimento, u=Depends(atual)):
    exigir(u, "GERENTE", "MATRIZ", unidade=d.unidade_id)
    with engine.begin() as c:
        repo = Repo(c)
        if d.tipo == "ENTRADA":
            repo.q("""INSERT INTO estoque VALUES (:u,:p,:q) ON CONFLICT (unidade_id, produto_id)
                DO UPDATE SET quantidade=estoque.quantidade+:q""", u=d.unidade_id, p=d.produto_id, q=d.quantidade)
        elif not repo.reservar(d.unidade_id, d.produto_id, d.quantidade):
            raise EstoqueInsuficiente("quantidade", "menor que a solicitada")
        repo.q("""INSERT INTO movimento_estoque (unidade_id, produto_id, usuario_id, tipo, quantidade)
            VALUES (:u,:p,:x,:t,:q)""", u=d.unidade_id, p=d.produto_id, x=u["id"], t=d.tipo, q=d.quantidade)
        repo.auditar(u["id"], "AJUSTE_ESTOQUE", "produto", d.produto_id, tipo=d.tipo, quantidade=d.quantidade)
    return d
