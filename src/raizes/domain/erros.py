from raizes.domain.regras import RegraViolada


class NaoEncontrado(Exception):
    pass


class Proibido(Exception):
    pass


class NaoAutenticado(Exception):
    pass


Conflito = RegraViolada


def desconto_fidelidade(subtotal: int, pontos: int) -> int:
    percentual = 10 if pontos >= 500 else 5 if pontos >= 200 else 0
    return subtotal * percentual // 100


def exigir(usuario, *perfis, unidade=None):
    if usuario["perfil"] not in perfis:
        raise Proibido("Perfil sem permissão")
    if unidade and usuario["perfil"] not in ("MATRIZ", "CLIENTE") and usuario["unidade_id"] != unidade:
        raise Proibido("Usuário de outra unidade")


class EstoqueInsuficiente(RegraViolada):
    codigo = "ESTOQUE_INSUFICIENTE"

    def __init__(self, campo, disponivel):
        super().__init__("Não há quantidade suficiente para um ou mais itens.")
        self.detalhes = [{"field": campo, "issue": f"Disponível: {disponivel}"}]
