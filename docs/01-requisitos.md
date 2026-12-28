# Análise e requisitos

## Atores
Cliente, Atendente, Cozinha, Gerente (restrito à sua unidade), Matriz, Serviço de pagamento (externo).

## Requisitos funcionais
| ID | Requisito | Aceite |
|----|-----------|--------|
| RF01 | Cardápio por unidade, com sazonalidade e variação regional | Item fora de época ou exigindo cozinha completa não é vendido |
| RF02 | Pedido por canalPedido: APP, TOTEM, BALCAO, PICKUP, WEB ou DELIVERY; filtrável | Canal registrado; repetição com a mesma chave não duplica |
| RF03 | Estoque por unidade | Sem saldo: HTTP 409 |
| RF04 | Acompanhamento de status | Só transições válidas |
| RF05 | Pagamento externo simulado | Aprovação, negativa e falha tratadas |
| RF06 | Pontos, desconto progressivo e campanhas | Somente com consentimento vigente |
| RF07 | Consentimento, revogação e anonimização | Histórico preservado sem identificação |
| RF08 | Relatórios e metas por unidade e região | Visão consolidada só para a Matriz |
| RF09 | Auditoria de cancelamentos, descontos, ajustes e acessos a dados pessoais | Registro imutável |

| RF10 | Cadastro, login e perfis | Token e permissão por perfil |
| RF11 | Gestão de unidades, produtos e cardápio | Só perfis autorizados |
| RF12 | Entrada e saída de estoque | Movimentação registrada |

**Prioridade:** primeiro o fluxo pedido, pagamento e status (RF02 a RF05), que gera a receita; depois acesso e privacidade; por fim fidelidade e relatórios.

## Requisitos não funcionais
| ID | Requisito | Meta proposta |
|----|-----------|---------------|
| RNF01 | Desempenho no pico | p95 < 500 ms com 100 usuários simultâneos |
| RNF02 | Disponibilidade | 99,5% mensal; API sem estado, replicável |
| RNF03 | Segurança | JWT, senha com hash, perfil e unidade |
| RNF04 | Privacidade | Minimização e finalidade (LGPD) |
| RNF05 | Resiliência | Timeout e idempotência no pagamento |

As metas são hipóteses de projeto, a validar por teste de carga.

## Ambiguidades e decisões
| Questão | Decisão |
|---------|---------|
| Delivery aparece no roteiro, não entre os canais do estudo de caso | Aceito como canal; logística de entrega fora do escopo |
| Estoque de ingredientes ou de produtos | Produtos, por simplicidade; fichas técnicas são evolução |
| Quando baixar o estoque | Reserva na criação do pedido; devolução se negado ou cancelado |
| Pagamento sem resposta | Fica pendente (não é negativa) até reconciliação |
| Idade no perfil de fidelidade | Só ano de nascimento, opcional e com consentimento |
| Unidade sem internet | Fora do escopo; evolução com fila local |
| Pesos de avaliação divergem entre os documentos | Prevalece o roteiro da trilha |
