"""A long random ref that links an outing to the Sauce chat it started from."""
import sqlalchemy as sa
from alembic import op

revision = "0014_connector_ref"
down_revision = "0013_user_token_version"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("outings", sa.Column("connector_ref", sa.Text(), nullable=True))
    op.create_unique_constraint("uq_outings_connector_ref", "outings", ["connector_ref"])


def downgrade() -> None:
    op.drop_constraint("uq_outings_connector_ref", "outings", type_="unique")
    op.drop_column("outings", "connector_ref")
