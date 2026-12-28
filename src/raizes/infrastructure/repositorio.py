import json
import os

from sqlalchemy import create_engine, text

engine = create_engine(os.environ["DATABASE_URL"], pool_pre_ping=True, pool_size=20, max_overflow=20)
VENDIDOS = "('PAGO','EM_PREPARO','PRONTO','ENTREGUE')"


class Repo:
    def __init__(self, conexao):
        self.c = conexao

    def q(self, sql, **p):
        return self.c.execute(text(sql), p)

    def um(self, sql, **p):
        return self.q(sql, **p).mappings().first()

    def todos(self, sql, **p):
        return [dict(r) for r in self.q(sql, **p).mappings()]

    def usuario(self, **f):
        campo = "email" if "email" in f else "id"
        return self.um(f"SELECT * FROM usuario WHERE {campo}=:{campo} AND anonimizado_em IS NULL", **f)

    def auditar(self, usuario, acao, entidade, entidade_id, **detalhe):
        self.q("""INSERT INTO auditoria (usuario_id, acao, entidade, entidade_id, detalhe)
            VALUES (:u,:a,:e,:i,CAST(:d AS jsonb))""", u=usuario, a=acao, e=entidade,
               i=entidade_id, d=json.dumps(detalhe))

    def cardapio(self, unidade):
        return self.todos("""SELECT c.*, p.nome, p.requer_cozinha_completa, u.cozinha_completa,
            COALESCE(e.quantidade,0) AS saldo FROM cardapio_item c
            JOIN produto p ON p.id=c.produto_id JOIN unidade u ON u.id=c.unidade_id
            LEFT JOIN estoque e USING (unidade_id, produto_id) WHERE c.unidade_id=:u""", u=unidade)

    def pedido(self, pedido_id, travar=False):
        p = self.um("SELECT * FROM pedido WHERE id=:i" + (" FOR UPDATE" if travar else ""), i=pedido_id)
        if not p:
            return None
        itens = self.todos("""SELECT produto_id, quantidade, preco_centavos FROM item_pedido
            WHERE pedido_id=:i ORDER BY produto_id""", i=pedido_id)
        pagamentos = self.todos("""SELECT id, status, payload, criado_em FROM pagamento
            WHERE pedido_id=:i ORDER BY id""", i=pedido_id)
        return dict(p) | {"itens": itens, "pagamentos": pagamentos}

    def reservar(self, unidade, produto, qtd):
        return self.q("""UPDATE estoque SET quantidade=quantidade-:q WHERE unidade_id=:u
            AND produto_id=:p AND quantidade>=:q""", u=unidade, p=produto, q=qtd).rowcount == 1

    def devolver(self, pedido):
        for i in pedido["itens"]:
            self.reservar(pedido["unidade_id"], i["produto_id"], -i["quantidade"])

    def status(self, pedido_id, novo):
        self.q("UPDATE pedido SET status=:s WHERE id=:i", s=novo, i=pedido_id)

    def consentiu(self, usuario):
        return bool(usuario and self.um("""SELECT 1 FROM consentimento WHERE usuario_id=:u
            AND finalidade='fidelidade' AND revogado_em IS NULL""", u=usuario))

    def saldo_pontos(self, usuario):
        return self.um("SELECT COALESCE(SUM(quantidade),0) AS s FROM pontos WHERE usuario_id=:u",
                       u=usuario)["s"]

    def pontuar(self, usuario, pedido_id, qtd):
        self.q("INSERT INTO pontos (usuario_id, pedido_id, quantidade) VALUES (:u,:p,:q)",
               u=usuario, p=pedido_id, q=qtd)

    def pagina(self, sql, ordem, page, limit, **p):
        total = self.um(f"SELECT COUNT(*) AS n FROM ({sql}) t", **p)["n"]
        itens = self.todos(f"{sql} ORDER BY {ordem} LIMIT :lim OFFSET :pular",
                           lim=limit, pular=(page - 1) * limit, **p)
        return {"page": page, "limit": limit, "total": total, "items": itens}

    def estornar_pontos(self, cliente, pedido_id):
        saldo = self.um("SELECT COALESCE(SUM(quantidade),0) AS s FROM pontos WHERE pedido_id=:p",
                        p=pedido_id)["s"]
        if saldo:
            self.pontuar(cliente, pedido_id, -saldo)

    def existe(self, tabela, ident):
        return self.um(f"SELECT 1 FROM {tabela} WHERE id=:i", i=ident) is not None
