from dataclasses import dataclass, field
from datetime import date
from enum import StrEnum


class RegraViolada(Exception):
    codigo = "REGRA_VIOLADA"
    detalhes: list = []


class Status(StrEnum):
    AGUARDANDO_PAGAMENTO = "AGUARDANDO_PAGAMENTO"
    PAGO = "PAGO"
    PAGAMENTO_NEGADO = "PAGAMENTO_NEGADO"
    EM_PREPARO = "EM_PREPARO"
    PRONTO = "PRONTO"
    ENTREGUE = "ENTREGUE"
    CANCELADO = "CANCELADO"


TRANSICOES = {
    Status.AGUARDANDO_PAGAMENTO: {Status.PAGO, Status.PAGAMENTO_NEGADO, Status.CANCELADO},
    Status.PAGO: {Status.EM_PREPARO, Status.CANCELADO},
    Status.EM_PREPARO: {Status.PRONTO, Status.CANCELADO},
    Status.PRONTO: {Status.ENTREGUE},
}


@dataclass(frozen=True)
class ItemCardapio:
    disponivel: bool = True
    requer_cozinha_completa: bool = False
    mes_inicio: int | None = None
    mes_fim: int | None = None

    def vendavel(self, cozinha_completa: bool, hoje: date) -> bool:
        if not self.disponivel or (self.requer_cozinha_completa and not cozinha_completa):
            return False
        if self.mes_inicio is None or self.mes_fim is None:
            return True
        if self.mes_inicio <= self.mes_fim:
            return self.mes_inicio <= hoje.month <= self.mes_fim
        return hoje.month >= self.mes_inicio or hoje.month <= self.mes_fim


@dataclass(frozen=True)
class ItemPedido:
    produto_id: int
    quantidade: int
    preco_centavos: int

    def __post_init__(self):
        if self.quantidade <= 0 or self.preco_centavos < 0:
            raise RegraViolada("Quantidade ou preço inválido")


@dataclass
class Pedido:
    itens: list[ItemPedido]
    desconto_centavos: int = 0
    status: Status = field(default=Status.AGUARDANDO_PAGAMENTO)

    def __post_init__(self):
        if not self.itens:
            raise RegraViolada("Pedido sem itens")
        if not 0 <= self.desconto_centavos <= self.subtotal():
            raise RegraViolada("Desconto inválido")

    def subtotal(self) -> int:
        return sum(i.quantidade * i.preco_centavos for i in self.itens)

    def total(self) -> int:
        return self.subtotal() - self.desconto_centavos

    def mudar_status(self, novo: Status) -> None:
        if novo not in TRANSICOES.get(self.status, set()):
            raise RegraViolada(f"Transição inválida: {self.status} -> {novo}")
        self.status = novo
