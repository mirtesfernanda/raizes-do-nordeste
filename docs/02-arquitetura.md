# Arquitetura

Monólito modular em camadas. Microsserviços aumentariam custo e pontos de falha sem necessidade no porte atual.

```mermaid
flowchart LR
  C[App / Totem / Balcão / Pick-up] --> LB[Balanceador] --> API
  API --> AP[Aplicação] --> D[Domínio]
  AP --> I[Infraestrutura]
  I --> DB[(PostgreSQL)]
  I --> PG[Pagamento externo simulado]
```
O domínio não importa framework nem banco. A aplicação usa diretamente os adaptadores de infraestrutura; extrair interfaces é uma evolução.

## Fluxo do pedido
```mermaid
sequenceDiagram
  Canal->>API: POST /pedidos (Idempotency-Key)
  API->>Banco: transação: reserva estoque e grava pedido
  API->>Pagamento: solicita (com timeout)
  alt aprovado
    API->>Banco: PAGO
  else negado
    API->>Banco: PAGAMENTO_NEGADO e devolve estoque
  else sem resposta
    API->>Banco: mantém AGUARDANDO_PAGAMENTO
  end
```

## Decisões
- **PostgreSQL:** transações e restrições; baixa de estoque com `UPDATE ... WHERE quantidade >= n` evita venda duplicada.
- **Valores em centavos:** sem erro de arredondamento.
- **API sem estado:** escala horizontal no pico.
- **Auditoria somente inserção:** garantida por gatilho no banco.
- **LGPD:** consentimento por finalidade, revogável; anonimização remove nome, e-mail e nascimento e mantém os pedidos.
