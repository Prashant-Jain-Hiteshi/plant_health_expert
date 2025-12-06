from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import ENUM as PGEnum

# revision identifiers, used by Alembic.
revision = "0001_add_names"
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    bind = op.get_bind()
    insp = sa.inspect(bind)

    if not insp.has_table("users"):
        # Ensure enum type exists (Postgres has no IF NOT EXISTS for enum create)
        op.execute(
            sa.text(
                """
                DO $$
                BEGIN
                    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'userrole') THEN
                        CREATE TYPE userrole AS ENUM ('super_admin', 'admin');
                    END IF;
                END$$;
                """
            )
        )
        userrole = PGEnum("super_admin", "admin", name="userrole", create_type=False)

        # Create users table aligned with current model mapping without triggering enum creation
        op.execute(
            sa.text(
                """
                CREATE TABLE users (
                    id UUID PRIMARY KEY,
                    email VARCHAR NOT NULL UNIQUE,
                    password VARCHAR NOT NULL,
                    "firstName" VARCHAR,
                    "lastName" VARCHAR,
                    role userrole NOT NULL DEFAULT 'admin',
                    tenant_id UUID,
                    "isActive" BOOLEAN NOT NULL DEFAULT TRUE,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
                    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
                );
                """
            )
        )
    else:
        # Add columns only if they don't already exist
        existing_cols = {c["name"] for c in insp.get_columns("users")}
        if "firstName" not in existing_cols:
            op.add_column("users", sa.Column("firstName", sa.String(), nullable=True))
        if "lastName" not in existing_cols:
            op.add_column("users", sa.Column("lastName", sa.String(), nullable=True))


def downgrade() -> None:
    bind = op.get_bind()
    insp = sa.inspect(bind)
    if insp.has_table("users"):
        existing_cols = {c["name"] for c in insp.get_columns("users")}
        if "lastName" in existing_cols:
            op.drop_column("users", "lastName")
        if "firstName" in existing_cols:
            op.drop_column("users", "firstName")
