import re
from datetime import datetime, timezone
from typing import Literal

import jwt
from fastapi import Depends, Query
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel

from raizes.domain.erros import NaoAutenticado
from raizes.infrastructure.repositorio import Repo, engine
from raizes.infrastructure.servicos import ler_token

Canal = Literal["APP", "TOTEM", "BALCAO", "PICKUP", "WEB", "DELIVERY"]
Simulacao = Literal["APROVAR", "NEGAR", "FALHAR"]
bearer = HTTPBearer(auto_error=False)


class Entrada(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)


class Erro(BaseModel):
    error: str
    message: str
    details: list
    timestamp: str
    path: str


def erro(request, status, codigo, mensagem, detalhes=()):
    return JSONResponse({"error": codigo, "message": mensagem, "details": list(detalhes),
                         "timestamp": datetime.now(timezone.utc).isoformat(),
                         "path": request.url.path}, status)


def camel(o):
    if isinstance(o, list):
        return [camel(i) for i in o]
    if isinstance(o, dict):
        return {"canalPedido" if k == "canal" else re.sub(r"_(\w)", lambda m: m[1].upper(), k): camel(v)
                for k, v in o.items()}
    return o


class CamelJSON(JSONResponse):
    def render(self, content):
        return super().render(camel(content))


def paginacao(page: int = Query(1, ge=1), limit: int = Query(10, ge=1, le=100)):
    return {"page": page, "limit": limit}


def atual(cred: HTTPAuthorizationCredentials | None = Depends(bearer)):
    try:
        uid = ler_token(cred.credentials) if cred else None
    except jwt.PyJWTError:
        uid = None
    with engine.begin() as c:
        usuario = Repo(c).usuario(id=uid) if uid else None
    if not usuario:
        raise NaoAutenticado("Token ausente ou inválido")
    return usuario
