# Diagramas

## Casos de uso
```mermaid
flowchart LR
  CL[Cliente App/Web/Totem] --- U1([Cadastrar e autenticar]) & U2([Consultar cardápio]) & U3([Realizar pedido]) & U9([Fidelidade e consentimento])
  AT[Atendente] --- U3
  CZ[Cozinha] --- U4([Atualizar status])
  GE[Gerente/Administrador] --- U5([Movimentar estoque]) & U6([Cancelar pedido]) & U7([Gerir cardápio e unidades])
  U3 -. include .-> U8([Solicitar pagamento])
  U8 --- GW[Gateway externo]
```

## Feature: Realizar Pedido e Solicitar Pagamento
- **Pré-condições:** usuário autenticado; unidade e produtos cadastrados.
- **Fluxo principal:** informar canalPedido e itens; validar cardápio; reservar estoque; gravar pedido; solicitar pagamento; registrar retorno; atualizar status para PAGO.
- **Pós-condições:** pedido persistido, estoque baixado, retorno do gateway registrado e pontos creditados se houver consentimento.
- **Exceções:** produto inexistente (404); estoque insuficiente (409); pagamento negado (devolve estoque); sem resposta (permanece aguardando).
- **Regras:** Idempotency-Key obrigatória; preço vem do cardápio; desconto progressivo de 5% a partir de 200 pontos e 10% a partir de 500; resgate vale R$ 0,05 por ponto e exige consentimento; desconto manual só por gerente ou matriz.

## Promoções e campanhas
O desconto progressivo é a promoção implementada. Campanhas segmentadas ficam como proposta: regra com período, canal e percentual, aplicada apenas a clientes com consentimento específico.

## DER
```mermaid
erDiagram
  UNIDADE { bigint id PK
    string nome
    string regiao
    boolean cozinha_completa }
  USUARIO { bigint id PK
    bigint unidade_id FK
    string email UK
    string senha_hash
    string perfil }
  PRODUTO { bigint id PK
    string nome }
  CARDAPIO_ITEM { bigint unidade_id PK,FK
    bigint produto_id PK,FK
    int preco_centavos }
  ESTOQUE { bigint unidade_id PK,FK
    bigint produto_id PK,FK
    int quantidade }
  MOVIMENTO_ESTOQUE { bigint id PK
    bigint usuario_id FK
    string tipo
    int quantidade }
  PEDIDO { bigint id PK
    bigint unidade_id FK
    bigint cliente_id FK
    string canal
    string status
    int total_centavos
    string chave_idempotencia UK }
  ITEM_PEDIDO { bigint id PK
    bigint pedido_id FK
    bigint produto_id FK
    int quantidade
    int preco_centavos }
  PAGAMENTO { bigint id PK
    bigint pedido_id FK
    string status
    json payload }
  CONSENTIMENTO { bigint id PK
    bigint usuario_id FK
    string finalidade
    datetime revogado_em }
  PONTOS { bigint id PK
    bigint usuario_id FK
    bigint pedido_id FK
    int quantidade }
  META { bigint id PK
    bigint unidade_id FK
    date mes }
  AUDITORIA { bigint id PK
    bigint usuario_id FK
    string acao }
  UNIDADE |o--o{ USUARIO : emprega
  UNIDADE ||--o{ CARDAPIO_ITEM : oferta
  PRODUTO ||--o{ CARDAPIO_ITEM : compoe
  UNIDADE ||--o{ ESTOQUE : controla
  PRODUTO ||--o{ ESTOQUE : saldo
  UNIDADE ||--o{ MOVIMENTO_ESTOQUE : registra
  PRODUTO ||--o{ MOVIMENTO_ESTOQUE : movimenta
  USUARIO ||--o{ MOVIMENTO_ESTOQUE : executa
  UNIDADE ||--o{ PEDIDO : recebe
  USUARIO |o--o{ PEDIDO : faz
  PEDIDO ||--|{ ITEM_PEDIDO : contem
  PRODUTO ||--o{ ITEM_PEDIDO : referencia
  PEDIDO ||--o{ PAGAMENTO : tentativas
  USUARIO ||--o{ CONSENTIMENTO : concede
  USUARIO ||--o{ PONTOS : acumula
  PEDIDO |o--o{ PONTOS : origina
  UNIDADE ||--o{ META : possui
  USUARIO |o--o{ AUDITORIA : gera
```

## Classes de domínio
```mermaid
classDiagram
  class Pedido {
    +itens
    +desconto_centavos
    +status
    +subtotal()
    +total()
    +mudar_status()
  }
  class ItemPedido {
    +produto_id
    +quantidade
    +preco_centavos
  }
  class ItemCardapio {
    +disponivel
    +requer_cozinha_completa
    +vendavel()
  }
  class Status {
    <<enumeration>>
  }
  Pedido "1" *-- "1..*" ItemPedido
  Pedido --> Status
  ItemPedido ..> ItemCardapio
```
