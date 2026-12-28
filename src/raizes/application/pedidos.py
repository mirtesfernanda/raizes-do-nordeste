from datetime import datetime
import json
from zoneinfo import ZoneInfo

from raizes.domain.erros import Conflito, EstoqueInsuficiente, NaoEncontrado, Proibido, desconto_fidelidade, exigir
from raizes.domain.regras import ItemCardapio, ItemPedido, Pedido, Status
from raizes.infrastructure.repositorio import Repo, engine
from raizes.infrastructure.servicos import pagar

EQUIPE = ("ATENDENTE", "GERENTE", "MATRIZ")


def vendavel(linha) -> bool:
    item = ItemCardapio(linha["disponivel"], linha["requer_cozinha_completa"],
                        linha["mes_inicio"], linha["mes_fim"])
    hoje = datetime.now(ZoneInfo("America/Recife")).date()
    return item.vendavel(linha["cozinha_completa"], hoje)


def acessar(usuario, pedido):
    if not pedido:
        raise NaoEncontrado("Pedido não encontrado")
    if usuario["perfil"] == "CLIENTE" and pedido["cliente_id"] != usuario["id"]:
        raise Proibido("Pedido de outro cliente")
    exigir(usuario, "CLIENTE", "COZINHA", *EQUIPE, unidade=pedido["unidade_id"])
    return pedido


def criar(usuario, dados, chave):
    unidade = dados.unidade_id
    presencial = dados.canal_pedido in ("TOTEM", "BALCAO")
    exigir(usuario, *(EQUIPE if presencial else ("CLIENTE",)), unidade=unidade)
    if dados.desconto_centavos:
        exigir(usuario, "GERENTE", "MATRIZ", unidade=unidade)
    if not presencial and dados.cliente_id not in (None, usuario["id"]):
        raise Proibido("Cliente só pode pedir em nome próprio")
    cliente = dados.cliente_id if presencial else usuario["id"]
    with engine.begin() as c:
        repo = Repo(c)
        anterior = repo.um("SELECT id, unidade_id, cliente_id FROM pedido WHERE chave_idempotencia=:k", k=chave)
        if anterior:
            if (anterior["unidade_id"], anterior["cliente_id"]) != (unidade, cliente):
                raise Conflito("Chave de idempotência já utilizada")
            return repo.pedido(anterior["id"])
        if not repo.existe("unidade", unidade):
            raise NaoEncontrado("Unidade não encontrada")
        if cliente and not repo.usuario(id=cliente):
            raise NaoEncontrado("Cliente não encontrado")
        cardapio = {l["produto_id"]: l for l in repo.cardapio(unidade)}
        itens = []
        for i in sorted(dados.itens, key=lambda i: i.produto_id):
            if not repo.existe("produto", i.produto_id):
                raise NaoEncontrado(f"Produto {i.produto_id} não encontrado")
            linha = cardapio.get(i.produto_id)
            if not linha or not vendavel(linha):
                raise Conflito(f"Produto {i.produto_id} indisponível nesta unidade")
            if not repo.reservar(unidade, i.produto_id, i.quantidade):
                raise EstoqueInsuficiente(f"itens[{dados.itens.index(i)}].quantidade", linha["saldo"])
            itens.append(ItemPedido(i.produto_id, i.quantidade, linha["preco_centavos"]))
        desconto = dados.desconto_centavos
        resgate = dados.resgatar_pontos
        if resgate:
            repo.q("SELECT 1 FROM usuario WHERE id=:i FOR UPDATE", i=cliente)
            if presencial or not repo.consentiu(cliente) or repo.saldo_pontos(cliente) < resgate:
                raise Conflito("Resgate exige consentimento e saldo de pontos")
            desconto += resgate * 5
        elif not desconto and repo.consentiu(cliente):
            desconto = desconto_fidelidade(Pedido(itens).subtotal(), repo.saldo_pontos(cliente))
        pedido = Pedido(itens, desconto)
        novo = repo.um("""INSERT INTO pedido (unidade_id, cliente_id, canal, desconto_centavos,
            total_centavos, chave_idempotencia) VALUES (:u,:c,:n,:d,:t,:k) RETURNING id""",
            u=unidade, c=cliente, n=dados.canal_pedido, d=desconto, t=pedido.total(), k=chave)["id"]
        if resgate:
            repo.pontuar(cliente, novo, -resgate)
        for i in itens:
            repo.q("""INSERT INTO item_pedido (pedido_id, produto_id, quantidade, preco_centavos)
                VALUES (:o,:p,:q,:v)""", o=novo, p=i.produto_id, q=i.quantidade, v=i.preco_centavos)
        if dados.desconto_centavos:
            repo.auditar(usuario["id"], "DESCONTO", "pedido", novo, valor=desconto)
    return cobrar(usuario, novo, dados.simulacao)


def cobrar(usuario, pedido_id, simulacao):
    with engine.begin() as c:
        pedido = acessar(usuario, Repo(c).pedido(pedido_id))
    if pedido["status"] != Status.AGUARDANDO_PAGAMENTO:
        raise Conflito("Pedido não aguarda pagamento")
    # chamada externa fora da transação, para não prender o banco
    try:
        aprovado, retorno = pagar(pedido_id, pedido["total_centavos"], simulacao)
        resultado = "APROVADO" if aprovado else "NEGADO"
    except TimeoutError:
        resultado, retorno = "ERRO", {"retorno": "SEM_RESPOSTA"}
    with engine.begin() as c:
        repo = Repo(c)
        pedido = repo.pedido(pedido_id, travar=True)
        repo.q("""INSERT INTO pagamento (pedido_id, referencia_externa, status, payload)
               VALUES (:p,:r,:s,CAST(:j AS jsonb))""", p=pedido_id, r=retorno.get("transacaoId"),
               s=resultado, j=json.dumps(retorno))
        if pedido["status"] == Status.AGUARDANDO_PAGAMENTO and resultado != "ERRO":
            novo = Status.PAGO if resultado == "APROVADO" else Status.PAGAMENTO_NEGADO
            repo.status(pedido_id, novo)
            if novo == Status.PAGAMENTO_NEGADO:
                repo.devolver(pedido)
                repo.estornar_pontos(pedido["cliente_id"], pedido_id)
            elif repo.consentiu(pedido["cliente_id"]):
                repo.pontuar(pedido["cliente_id"], pedido_id, pedido["total_centavos"] // 100)
        return repo.pedido(pedido_id)


def mudar(usuario, pedido_id, novo, motivo=None):
    with engine.begin() as c:
        repo = Repo(c)
        atual = acessar(usuario, repo.pedido(pedido_id, travar=True))
        cancelar = novo == Status.CANCELADO
        exigir(usuario, *(("GERENTE", "MATRIZ") if cancelar else ("COZINHA", *EQUIPE)),
               unidade=atual["unidade_id"])
        itens = [ItemPedido(**i) for i in atual["itens"]]
        Pedido(itens, atual["desconto_centavos"], Status(atual["status"])).mudar_status(novo)
        repo.status(pedido_id, novo)
        if cancelar:
            repo.devolver(atual)
            repo.estornar_pontos(atual["cliente_id"], pedido_id)
            repo.auditar(usuario["id"], "CANCELAMENTO", "pedido", pedido_id, motivo=motivo)
        return repo.pedido(pedido_id)
