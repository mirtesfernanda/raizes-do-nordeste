"""Carga local: 100 usuários simultâneos. Requer a API em execução."""
import asyncio
import os
import time
import uuid

import httpx
from semear import semear

BASE = os.environ.get("BASE_URL", "http://127.0.0.1:8000")
SENHA = os.environ["SENHA_DEMO"]


async def main():
    d = semear(SENHA)
    async with httpx.AsyncClient(base_url=BASE, timeout=60,
                                 limits=httpx.Limits(max_connections=100)) as http:
        async def token(perfil):
            r = await http.post("/auth/login", json={"email": d["emails"][perfil], "senha": SENHA})
            r.raise_for_status()
            return {"Authorization": f"Bearer {r.json()['accessToken']}"}

        gerente, cliente = await token("GERENTE"), await token("CLIENTE")
        r = await http.post("/estoque/movimentacoes", headers=gerente, json={
            "unidadeId": d["unidade"], "produtoId": d["produto"], "tipo": "ENTRADA", "quantidade": 100000})
        r.raise_for_status()

        async def usuario():
            medidas = []
            for _ in range(5):
                for metodo, rota, extra in (
                    ("GET", f"/unidades/{d['unidade']}/cardapio", {}),
                    ("POST", "/pedidos", {
                        "headers": cliente | {"Idempotency-Key": str(uuid.uuid4())},
                        "json": {"unidadeId": d["unidade"], "canalPedido": "APP",
                                 "itens": [{"produtoId": d["produto"], "quantidade": 1}]}})):
                    inicio = time.perf_counter()
                    try:
                        ok = (await http.request(metodo, rota, **extra)).is_success
                    except httpx.HTTPError:
                        ok = False
                    medidas.append(((time.perf_counter() - inicio) * 1000, ok))
            return medidas

        inicio = time.perf_counter()
        medidas = [m for u in await asyncio.gather(*(usuario() for _ in range(100))) for m in u]
    tempos = sorted(t for t, _ in medidas)
    p95 = tempos[int(len(tempos) * 0.95) - 1]
    erros = sum(not ok for _, ok in medidas)
    print(f"requisicoes={len(medidas)} erros={erros} rps={len(medidas) / (time.perf_counter() - inicio):.0f}")
    print(f"p95={p95:.0f} ms meta=500 ms resultado={'ATENDE' if p95 < 500 and not erros else 'NAO ATENDE'}")


asyncio.run(main())
