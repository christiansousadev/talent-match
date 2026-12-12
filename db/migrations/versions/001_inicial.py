from alembic import op
import sqlalchemy as sa

revision = "001"
down_revision = None


def upgrade():
    op.create_table("documentos", sa.Column("id", sa.String, primary_key=True),
                    sa.Column("nome", sa.String), sa.Column("trechos", sa.JSON))
    op.create_table("analises", sa.Column("id", sa.String, primary_key=True),
                    sa.Column("documento", sa.String, sa.ForeignKey("documentos.id")),
                    sa.Column("vaga", sa.JSON), sa.Column("modo", sa.String),
                    sa.Column("evidencias", sa.JSON))
    op.create_table("revisoes", sa.Column("id", sa.Integer, primary_key=True),
                    sa.Column("analise", sa.String, sa.ForeignKey("analises.id")),
                    sa.Column("dados", sa.JSON))


def downgrade():
    for tabela in ("revisoes", "analises", "documentos"):
        op.drop_table(tabela)
