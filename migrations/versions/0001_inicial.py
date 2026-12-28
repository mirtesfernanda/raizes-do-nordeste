"""schema inicial"""
from alembic import op

revision = "0001"
down_revision = None

PK = "id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY"
QUANDO = "criado_em TIMESTAMPTZ NOT NULL DEFAULT now()"
UNI = "unidade_id BIGINT NOT NULL REFERENCES unidade"
PRO = "produto_id BIGINT NOT NULL REFERENCES produto"
USU = "usuario_id BIGINT NOT NULL REFERENCES usuario"

TABELAS = {
    "unidade": f"{PK}, nome TEXT NOT NULL, regiao TEXT NOT NULL, cozinha_completa BOOLEAN NOT NULL",
    "usuario": f"""{PK}, unidade_id BIGINT REFERENCES unidade, nome TEXT, email TEXT UNIQUE,
        senha_hash TEXT, ano_nascimento SMALLINT, anonimizado_em TIMESTAMPTZ,
        perfil TEXT NOT NULL CHECK (perfil IN ('CLIENTE','ATENDENTE','COZINHA','GERENTE','MATRIZ'))""",
    "produto": f"{PK}, nome TEXT NOT NULL, requer_cozinha_completa BOOLEAN NOT NULL DEFAULT false",
    "cardapio_item": f"""{UNI}, {PRO}, preco_centavos INT NOT NULL CHECK (preco_centavos >= 0),
        disponivel BOOLEAN NOT NULL DEFAULT true, variacao_regional TEXT,
        mes_inicio SMALLINT CHECK (mes_inicio BETWEEN 1 AND 12),
        mes_fim SMALLINT CHECK (mes_fim BETWEEN 1 AND 12), PRIMARY KEY (unidade_id, produto_id)""",
    "estoque": f"""{UNI}, {PRO}, quantidade INT NOT NULL CHECK (quantidade >= 0),
        PRIMARY KEY (unidade_id, produto_id)""",
    "pedido": f"""{PK}, {UNI}, cliente_id BIGINT REFERENCES usuario, {QUANDO},
        canal TEXT NOT NULL CHECK (canal IN ('APP','TOTEM','BALCAO','PICKUP','DELIVERY')),
        status TEXT NOT NULL DEFAULT 'AGUARDANDO_PAGAMENTO' CHECK (status IN
        ('AGUARDANDO_PAGAMENTO','PAGO','PAGAMENTO_NEGADO','EM_PREPARO','PRONTO','ENTREGUE','CANCELADO')),
        desconto_centavos INT NOT NULL DEFAULT 0 CHECK (desconto_centavos >= 0),
        total_centavos INT NOT NULL CHECK (total_centavos >= 0), chave_idempotencia TEXT NOT NULL UNIQUE""",
    "item_pedido": f"""{PK}, pedido_id BIGINT NOT NULL REFERENCES pedido, {PRO},
        quantidade INT NOT NULL CHECK (quantidade > 0), preco_centavos INT NOT NULL""",
    "pagamento": f"""{PK}, pedido_id BIGINT NOT NULL REFERENCES pedido, referencia_externa TEXT, {QUANDO},
        status TEXT NOT NULL CHECK (status IN ('PENDENTE','APROVADO','NEGADO','ERRO'))""",
    "consentimento": f"""{PK}, {USU}, finalidade TEXT NOT NULL, {QUANDO}, revogado_em TIMESTAMPTZ""",
    "pontos": f"{PK}, {USU}, pedido_id BIGINT REFERENCES pedido, quantidade INT NOT NULL, {QUANDO}",
    "meta": f"{PK}, {UNI}, mes DATE NOT NULL, valor_centavos BIGINT NOT NULL, UNIQUE (unidade_id, mes)",
    "auditoria": f"""{PK}, usuario_id BIGINT REFERENCES usuario, acao TEXT NOT NULL,
        entidade TEXT NOT NULL, entidade_id BIGINT, detalhe JSONB, {QUANDO}""",
}


def upgrade():
    bd = op.get_bind()
    for nome, colunas in TABELAS.items():
        bd.exec_driver_sql(f"CREATE TABLE {nome} ({colunas})")
    bd.exec_driver_sql("CREATE INDEX ix_pedido_unidade_data ON pedido (unidade_id, criado_em)")
    bd.exec_driver_sql("""CREATE FUNCTION bloquear_alteracao() RETURNS trigger LANGUAGE plpgsql AS
        $$ BEGIN RAISE EXCEPTION 'auditoria imutavel'; END $$""")
    bd.exec_driver_sql("""CREATE TRIGGER auditoria_imutavel BEFORE UPDATE OR DELETE ON auditoria
        FOR EACH ROW EXECUTE FUNCTION bloquear_alteracao()""")


def downgrade():
    for nome in reversed(TABELAS):
        op.execute(f"DROP TABLE {nome}")
    op.execute("DROP FUNCTION bloquear_alteracao")
