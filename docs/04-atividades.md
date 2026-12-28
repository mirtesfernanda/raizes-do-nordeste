# Diagramas de atividades (UML)

## Pedido
```mermaid
flowchart TD
  I((Início)) --> A[Escolher unidade e itens] --> B{Item vendável e com estoque?}
  B -- não --> E[Informar conflito] --> F((Fim))
  B -- sim --> C[Reservar estoque] --> D[Solicitar pagamento] --> R{Resposta}
  R -- aprovado --> P[Preparar] --> Q[Entregar] --> F
  R -- negado --> V[Devolver estoque] --> F
  R -- sem resposta --> W[Manter pendente] --> D
```

## Anonimização
```mermaid
flowchart TD
  I((Início)) --> A[Cliente autenticado pede exclusão] --> B[Remover identificação]
  B --> C[Revogar consentimentos] --> D[Registrar auditoria] --> F((Fim))
```
