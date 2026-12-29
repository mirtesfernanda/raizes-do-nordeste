from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import IntegrityError
from starlette.exceptions import HTTPException

from raizes.api import catalogo, contas, vendas
from raizes.api.comum import CamelJSON, Erro, erro
from raizes.domain.erros import NaoAutenticado, NaoEncontrado, Proibido
from raizes.domain.regras import RegraViolada

app = FastAPI(title="Raízes do Nordeste", version="1.0.0", default_response_class=CamelJSON,
              responses={c: {"model": Erro} for c in (401, 403, 404, 409, 422)})
for rota in (contas.router, catalogo.router, vendas.router):
    app.include_router(rota)

for classe, status, codigo in ((NaoAutenticado, 401, "NAO_AUTENTICADO"), (Proibido, 403, "SEM_PERMISSAO"),
                               (NaoEncontrado, 404, "NAO_ENCONTRADO")):
    def tratar(request, e, status=status, codigo=codigo):
        return erro(request, status, codigo, str(e))
    app.add_exception_handler(classe, tratar)


@app.exception_handler(RegraViolada)
def regra(request, e):
    return erro(request, 409, e.codigo, str(e), e.detalhes)


@app.exception_handler(IntegrityError)
def integridade(request, e):
    return erro(request, 409, "CONFLITO_DADOS", "Registro duplicado ou referência inexistente")


@app.exception_handler(RequestValidationError)
def validacao(request, e):
    detalhes = [{"field": ".".join(map(str, i["loc"][1:])), "issue": i["msg"]} for i in e.errors()]
    return erro(request, 422, "VALIDACAO", "Dados inválidos", detalhes)


@app.exception_handler(HTTPException)
def http(request, e):
    return erro(request, e.status_code, "ERRO_HTTP", str(e.detail))


@app.get("/", include_in_schema=False)
def raiz():
    return RedirectResponse(url="/docs")
