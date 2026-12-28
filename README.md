# Raízes do Nordeste — Back-end

API REST para rede de lanchonetes: pedidos multicanal, estoque por unidade, pagamento simulado, fidelidade e LGPD.

## Executar
Requisitos: Python 3.11+ e Docker.

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env && set -a && source .env && set +a
docker compose up -d --wait
alembic upgrade head
pytest -v
uvicorn raizes.api.main:app --app-dir src --port 8000
```
Swagger: `http://127.0.0.1:8000/docs`.

Em outro terminal, com o mesmo ambiente, defina `SENHA_DEMO`, rode `PYTHONPATH=src python scripts/semear.py` (seed) e depois `npx newman@6 run postman/raizes.postman_collection.json -e postman/local.env.json`.

## Estrutura
- `src/raizes/domain` regras de negócio
- `src/raizes/application` casos de uso
- `src/raizes/infrastructure` persistência e integrações
- `src/raizes/api` rotas e contratos
- `migrations`, `scripts`, `tests`, `postman`, `docs`
