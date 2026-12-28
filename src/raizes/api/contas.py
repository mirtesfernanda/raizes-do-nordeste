from typing import Literal

from fastapi import APIRouter, Depends
from pydantic import Field

from raizes.api.comum import Entrada, atual, paginacao
from raizes.domain.erros import NaoAutenticado, Proibido, exigir
from raizes.infrastructure.repositorio import Repo, engine
from raizes.infrastructure.servicos import conferir, emitir_token, gerar_hash

router = APIRouter()


class Login(Entrada):
    email: str = Field(pattern=r"^\S+@\S+\.\S+$", examples=["cliente@exemplo.com"])
    senha: str = Field(min_length=8, max_length=72)


class Cadastro(Login):
    nome: str = Field(min_length=2)
    consentimento_fidelidade: bool = False


class NovoUsuario(Login):
    nome: str = Field(min_length=2)
    perfil: Literal["ATENDENTE", "COZINHA", "GERENTE", "MATRIZ"]
    unidade_id: int | None = None


class Consentimento(Entrada):
    aceito: bool


def consentir(repo, uid, aceito):
    repo.q("UPDATE consentimento SET revogado_em=now() WHERE usuario_id=:u AND revogado_em IS NULL", u=uid)
    if aceito:
        repo.q("INSERT INTO consentimento (usuario_id, finalidade) VALUES (:u,'fidelidade')", u=uid)


def inserir(repo, d, perfil, unidade=None):
    return repo.um("""INSERT INTO usuario (nome, email, senha_hash, perfil, unidade_id)
        VALUES (:n,:e,:s,:p,:u) RETURNING id""", n=d.nome, e=d.email.lower(),
        s=gerar_hash(d.senha), p=perfil, u=unidade)["id"]


@router.post("/auth/cadastro", status_code=201, tags=["auth"])
def cadastro(d: Cadastro):
    with engine.begin() as c:
        repo = Repo(c)
        uid = inserir(repo, d, "CLIENTE")
        consentir(repo, uid, d.consentimento_fidelidade)
    return {"id": uid}


@router.post("/auth/login", tags=["auth"])
def login(d: Login):
    with engine.begin() as c:
        u = Repo(c).usuario(email=d.email.lower())
    if not u or not conferir(d.senha, u["senha_hash"]):
        raise NaoAutenticado("Credenciais inválidas")
    return {"access_token": emitir_token(u["id"]), "token_type": "bearer"}


@router.post("/usuarios", status_code=201, tags=["usuarios"])
def criar_usuario(d: NovoUsuario, u=Depends(atual)):
    exigir(u, "GERENTE", "MATRIZ")
    if u["perfil"] == "GERENTE" and (d.perfil not in ("ATENDENTE", "COZINHA") or d.unidade_id != u["unidade_id"]):
        raise Proibido("Gerente só cadastra a equipe da própria unidade")
    with engine.begin() as c:
        repo = Repo(c)
        uid = inserir(repo, d, d.perfil, d.unidade_id)
        repo.auditar(u["id"], "CADASTRO_EQUIPE", "usuario", uid, perfil=d.perfil)
    return {"id": uid}


@router.get("/usuarios", tags=["usuarios"])
def listar_usuarios(pg=Depends(paginacao), u=Depends(atual)):
    exigir(u, "MATRIZ")
    with engine.begin() as c:
        repo = Repo(c)
        repo.auditar(u["id"], "LISTAGEM_USUARIOS", "usuario", None)
        return repo.pagina("SELECT id, nome, email, perfil, unidade_id FROM usuario", "id", **pg)


@router.get("/usuarios/me", tags=["usuarios"])
def meus_dados(u=Depends(atual)):
    with engine.begin() as c:
        repo = Repo(c)
        repo.auditar(u["id"], "ACESSO_DADOS", "usuario", u["id"])
        return {k: u[k] for k in ("id", "nome", "email", "perfil")} | {
            "consentimento_fidelidade": repo.consentiu(u["id"])}


@router.put("/usuarios/me/consentimento", tags=["usuarios"])
def consentimento(d: Consentimento, u=Depends(atual)):
    exigir(u, "CLIENTE")
    with engine.begin() as c:
        consentir(Repo(c), u["id"], d.aceito)
    return {"aceito": d.aceito}


@router.delete("/usuarios/me", status_code=204, tags=["usuarios"])
def anonimizar(u=Depends(atual)):
    exigir(u, "CLIENTE")
    with engine.begin() as c:
        repo = Repo(c)
        consentir(repo, u["id"], False)
        repo.q("""UPDATE usuario SET nome=NULL, email=NULL, senha_hash=NULL, ano_nascimento=NULL,
            anonimizado_em=now() WHERE id=:u""", u=u["id"])
        repo.auditar(u["id"], "ANONIMIZACAO", "usuario", u["id"])


@router.get("/fidelidade/saldo", tags=["fidelidade"])
def saldo(u=Depends(atual)):
    exigir(u, "CLIENTE")
    with engine.begin() as c:
        return {"pontos": Repo(c).saldo_pontos(u["id"])}
