"""complete environmental_factors schema

Revision ID: b3a7f2e1d9c0
Revises: 7e1a92ac99c9
Create Date: 2025-12-08 19:12:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "b3a7f2e1d9c0"
down_revision: Union[str, None] = "uuid_conversion_001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    insp = sa.inspect(bind)

    # Ensure table exists (created earlier by add_alert_management_tables)
    if not insp.has_table("environmental_factors"):
        op.create_table(
            "environmental_factors",
            sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
            sa.Column("factor_name", sa.String(length=100), nullable=False),
            sa.Column("description", sa.String(length=500), nullable=True),
            sa.Column("unit", sa.String(length=20), nullable=True),
            sa.Column("category", sa.String(length=50), nullable=True),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
            sa.Column("tenant_id", sa.String(length=36), nullable=False),
            sa.PrimaryKeyConstraint("id"),
        )
    else:
        cols = {c["name"] for c in insp.get_columns("environmental_factors")}

        # Add columns if missing. Use nullable=True first to avoid failures on existing rows; adjust to NOT NULL afterwards.
        added_cols = []
        if "factor_name" not in cols:
            op.add_column("environmental_factors", sa.Column("factor_name", sa.String(length=100), nullable=True))
            added_cols.append("factor_name")
        if "description" not in cols:
            op.add_column("environmental_factors", sa.Column("description", sa.String(length=500), nullable=True))
        if "unit" not in cols:
            op.add_column("environmental_factors", sa.Column("unit", sa.String(length=20), nullable=True))
        if "category" not in cols:
            op.add_column("environmental_factors", sa.Column("category", sa.String(length=50), nullable=True))
        if "created_at" not in cols:
            op.add_column(
                "environmental_factors",
                sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
            )
        if "updated_at" not in cols:
            op.add_column(
                "environmental_factors",
                sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
            )
        if "tenant_id" not in cols:
            op.add_column("environmental_factors", sa.Column("tenant_id", sa.String(length=36), nullable=True))
            added_cols.append("tenant_id")

        # If table is empty, enforce NOT NULL now. If it has rows, you may need to backfill first (unlikely here).
        try:
            count = bind.execute(sa.text("SELECT COUNT(1) FROM environmental_factors")).scalar() or 0
        except Exception:
            count = 0

        if count == 0:
            # Safe to set NOT NULL
            if "factor_name" in added_cols:
                op.alter_column("environmental_factors", "factor_name", existing_type=sa.String(length=100), nullable=False)
            if "tenant_id" in added_cols:
                op.alter_column("environmental_factors", "tenant_id", existing_type=sa.String(length=36), nullable=False)
        else:
            # If rows exist, leave as nullable to avoid failing deploy; a follow-up data backfill + alter can be added later.
            pass

    # Indexes
    existing_indexes = {ix["name"] for ix in insp.get_indexes("environmental_factors")}

    if "idx_environmental_factors_tenant_factor" not in existing_indexes:
        op.create_index(
            "idx_environmental_factors_tenant_factor",
            "environmental_factors",
            ["tenant_id", "factor_name"],
        )
    if "idx_environmental_factors_category" not in existing_indexes:
        op.create_index(
            "idx_environmental_factors_category",
            "environmental_factors",
            ["category"],
        )

    # Unique constraint to match ORM unique=True on factor_name (global uniqueness)
    # Use constraint name to allow safe drop in downgrade
    # If it already exists under a different name, this will no-op.
    existing_constraints = {c["name"] for c in insp.get_unique_constraints("environmental_factors")}
    if "uq_environmental_factors_factor_name" not in existing_constraints:
        try:
            op.create_unique_constraint(
                "uq_environmental_factors_factor_name",
                "environmental_factors",
                ["factor_name"],
            )
        except Exception:
            # Some backends treat unique as index; ignore if already present
            pass


def downgrade() -> None:
    # Drop unique constraint (if present)
    try:
        op.drop_constraint("uq_environmental_factors_factor_name", "environmental_factors", type_="unique")
    except Exception:
        pass

    # Drop indexes (if present)
    for ix in [
        "idx_environmental_factors_tenant_factor",
        "idx_environmental_factors_category",
    ]:
        try:
            op.drop_index(ix, table_name="environmental_factors")
        except Exception:
            pass

    # Drop columns in reverse-safe order (ignore if missing)
    for col in [
        "tenant_id",
        "updated_at",
        "created_at",
        "category",
        "unit",
        "description",
        "factor_name",
    ]:
        try:
            op.drop_column("environmental_factors", col)
        except Exception:
            pass
