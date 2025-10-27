"""merge_all_heads

Revision ID: 7e1a92ac99c9
Revises: alert_mgmt_001, c60bf4f91016
Create Date: 2025-10-24 14:36:50.329093

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '7e1a92ac99c9'
down_revision: Union[str, None] = ('alert_mgmt_001', 'c60bf4f91016')
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
