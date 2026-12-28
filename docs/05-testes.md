# Plano de testes

14 cenários na coleção Postman (8 positivos e 6 negativos), além de testes pytest. Evidências: saídas do pytest, newman e carga.

| ID | Cenário | Endpoint | Pré-condição | Esperado | Evidência |
|--|--|--|--|--|--|
| T01 | Login válido | POST /auth/login | Dados semeados e login | 200 + accessToken | newman, item T01 |
| T02 | Login da matriz | POST /auth/login | Dados semeados e login | 200 | newman, item T02 |
| T03 | Sem token | GET /pedidos | - | 401 | newman, item T03 |
| T04 | Cliente lista usuários | GET /usuarios | Dados semeados e login | 403 | newman, item T04 |
| T05 | Sem canalPedido | POST /pedidos | Dados semeados e login | 422 | newman, item T05 |
| T06 | Quantidade não numérica | POST /pedidos | Dados semeados e login | 422 | newman, item T06 |
| T07 | Produto inexistente | POST /pedidos | Dados semeados e login | 404 | newman, item T07 |
| T08 | Acima do estoque | POST /pedidos | Dados semeados e login | 409 | newman, item T08 |
| T09 | Pedido aprovado | POST /pedidos | Dados semeados e login | 201, PAGO | newman, item T09 |
| T10 | Pagamento recusado | POST /pedidos | Dados semeados e login | 201, PAGAMENTO_NEGADO | newman, item T10 |
| T11 | Cardápio | GET /unidades/{id}/cardapio | Dados semeados | 200 | newman, item T11 |
| T12 | Filtro por canal | GET /pedidos | Dados semeados e login | 200 paginado | newman, item T12 |
| T13 | Cancelar pedido de T09 | POST /pedidos/{id}/cancelamento | T02 e T09 | 200, CANCELADO | newman, item T13 |
| T14 | Consultar auditoria | GET /auditoria | T02 | 200 | newman, item T14 |

## Desempenho
Cenário de carga com 100 usuários simultâneos (`scripts/carga.py`), meta p95 < 500 ms, em ambiente de desenvolvimento.
