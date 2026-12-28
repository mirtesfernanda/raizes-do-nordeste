import hashlib
import hmac
import os
import time
import uuid

import jwt


def gerar_hash(senha: str, sal: bytes | None = None) -> str:
    sal = sal or os.urandom(16)
    return sal.hex() + ":" + hashlib.scrypt(senha.encode(), salt=sal, n=2**14, r=8, p=1).hex()


def conferir(senha: str, salvo: str) -> bool:
    return hmac.compare_digest(gerar_hash(senha, bytes.fromhex(salvo.split(":")[0])), salvo)


def emitir_token(usuario_id: int) -> str:
    dados = {"sub": str(usuario_id), "exp": int(time.time()) + 3600}
    return jwt.encode(dados, os.environ["JWT_SECRET"], algorithm="HS256")


def ler_token(token: str) -> int:
    return int(jwt.decode(token, os.environ["JWT_SECRET"], algorithms=["HS256"])["sub"])


def pagar(pedido_id: int, valor: int, simulacao: str) -> tuple[bool, dict]:
    """Dublê do serviço externo de pagamento."""
    if simulacao == "FALHAR":
        raise TimeoutError("Pagamento sem resposta")
    aprovado = simulacao == "APROVAR"
    return aprovado, {"gateway": "MOCK", "transacaoId": str(uuid.uuid4()), "valorCentavos": valor,
                      "retorno": "APROVADO" if aprovado else "NEGADO"}
