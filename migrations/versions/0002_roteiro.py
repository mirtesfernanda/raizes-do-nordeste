"""canal WEB, retorno do pagamento e movimentação de estoque"""
from alembic import op

revision = "0002"
down_revision = "0001"


def upgrade():
    for sql in (
        "ALTER TABLE pedido DROP CONSTRAINT pedido_canal_check",
        """ALTER TABLE pedido ADD CONSTRAINT pedido_canal_check
           CHECK (canal IN ('APP','TOTEM','BALCAO','PICKUP','WEB','DELIVERY'))""",
        "ALTER TABLE pagamento ADD COLUMN payload JSONB",
        """CREATE TABLE movimento_estoque (id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
           unidade_id BIGINT NOT NULL REFERENCES unidade, produto_id BIGINT NOT NULL REFERENCES produto,
           usuario_id BIGINT NOT NULL REFERENCES usuario, tipo TEXT NOT NULL CHECK (tipo IN ('ENTRADA','SAIDA')),
           quantidade INT NOT NULL CHECK (quantidade > 0), criado_em TIMESTAMPTZ NOT NULL DEFAULT now())""",
        "CREATE INDEX ix_pedido_canal_status ON pedido (canal, status)",
    ):
        op.execute(sql)


def downgrade():
    op.execute("DROP TABLE movimento_estoque")
    op.execute("ALTER TABLE pagamento DROP COLUMN payload")
    op.execute("DROP INDEX ix_pedido_canal_status")
