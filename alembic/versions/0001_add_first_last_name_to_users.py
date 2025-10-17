from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = "0001_add_names"
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    # Add nullable columns matching old Prisma schema (camelCase)
    op.add_column("users", sa.Column("firstName", sa.String(), nullable=True))
    op.add_column("users", sa.Column("lastName", sa.String(), nullable=True))


def downgrade() -> None:
    op.drop_column("users", "lastName")
    op.drop_column("users", "firstName")
