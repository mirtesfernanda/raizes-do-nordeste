# API e endpoints

Contrato completo no Swagger. Autenticação por `Authorization: Bearer`.

| Método e rota | Permissão | Entrada | Sucesso |
|--|--|--|--|
| POST /auth/cadastro | público | nome, email, senha | 201 id |
| POST /auth/login | público | email, senha | accessToken |
| POST /usuarios | gerente, matriz | nome, email, senha, perfil, unidadeId | 201 id |
| GET /usuarios | matriz | page, limit | página |
| GET, DELETE /usuarios/me | autenticado (excluir: cliente) | - | dados ou 204 |
| PUT /usuarios/me/consentimento | cliente | aceito | aceito |
| GET /unidades, /produtos | público | page, limit | página |
| POST /unidades, /produtos | matriz | dados do cadastro | 201 registro |
| GET /unidades/{id}/cardapio | público | - | itens vendáveis |
| PUT /unidades/{id}/cardapio/{produtoId} | gerente, matriz | precoCentavos, disponivel, período | item |
| GET /estoque | equipe | unidadeId, page, limit | página |
| POST /estoque/movimentacoes | gerente, matriz | unidadeId, produtoId, tipo, quantidade | 201 movimento |
| POST /pedidos | cliente; equipe no totem/balcão | Idempotency-Key, pedido | 201 pedido |
| GET /pedidos | autenticado, por escopo | canalPedido, status, page, limit | página |
| GET /pedidos/{id} | dono ou unidade | - | pedido |
| PATCH /pedidos/{id}/status | equipe | status | pedido |
| POST /pedidos/{id}/cancelamento | gerente, matriz | motivo | pedido |
| POST, GET /pagamentos | dono ou unidade | pedidoId, simulacao | pedido ou retornos |
| GET /fidelidade/saldo | cliente | - | pontos |
| GET /relatorios/vendas | matriz | - | totais por região, unidade e canal |
| GET /auditoria | matriz | page, limit | página |

Status: 200, 201, 204, 401 (sem autenticação), 403 (perfil ou unidade), 404 (inexistente), 409 (regra ou conflito), 422 (validação).

## Criar pedido
```json
{"canalPedido": "TOTEM", "unidadeId": 1, "clienteId": 3, "formaPagamento": "MOCK",
 "itens": [{"produtoId": 1, "quantidade": 2}]}
```
Resposta (resumida):
```json
{"id": 10, "canalPedido": "TOTEM", "status": "PAGO", "totalCentavos": 3000}
```

## Padrão de erro
```json
{"error": "ESTOQUE_INSUFICIENTE", "message": "Não há quantidade suficiente para um ou mais itens.",
 "details": [{"field": "itens[0].quantidade", "issue": "Disponível: 1"}],
 "timestamp": "2026-02-05T12:00:00Z", "path": "/pedidos"}
```
