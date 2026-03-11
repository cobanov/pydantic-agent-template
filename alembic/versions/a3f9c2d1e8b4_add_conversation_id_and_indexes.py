"""add conversation_id and indexes

Revision ID: a3f9c2d1e8b4
Revises: ee1eaff74b2a
Create Date: 2026-03-11 14:00:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "a3f9c2d1e8b4"
down_revision: Union[str, Sequence[str], None] = "ee1eaff74b2a"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table("conversations") as batch_op:
        batch_op.add_column(sa.Column("conversation_id", sa.String(36), nullable=True))
        batch_op.create_index("ix_conversations_conversation_id", ["conversation_id"])
        batch_op.create_index("ix_conversations_created_at", ["created_at"])


def downgrade() -> None:
    with op.batch_alter_table("conversations") as batch_op:
        batch_op.drop_index("ix_conversations_created_at")
        batch_op.drop_index("ix_conversations_conversation_id")
        batch_op.drop_column("conversation_id")
