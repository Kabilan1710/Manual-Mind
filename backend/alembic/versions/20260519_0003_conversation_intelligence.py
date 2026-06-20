"""Add conversation intelligence persistence.

Revision ID: 20260519_0003
Revises: 20260519_0002
Create Date: 2026-05-19
"""
from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "20260519_0003"
down_revision = "20260519_0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "conversation_sessions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("session_id", sa.String(length=64), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=True),
        sa.Column("device_name", sa.String(length=255), nullable=True),
        sa.Column("device_type", sa.String(length=255), nullable=True),
        sa.Column("summary", sa.String(length=4000), nullable=True),
        sa.Column("memory_state", sa.JSON(), nullable=True),
        sa.Column("troubleshooting_state", sa.JSON(), nullable=True),
        sa.Column("last_confidence_score", sa.Float(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_conversation_sessions_id", "conversation_sessions", ["id"])
    op.create_index("ix_conversation_sessions_session_id", "conversation_sessions", ["session_id"], unique=True)
    op.create_index("ix_conversation_sessions_user_id", "conversation_sessions", ["user_id"])

    op.add_column("chat_history", sa.Column("session_id", sa.String(length=64), nullable=True))
    op.add_column("chat_history", sa.Column("intent", sa.String(length=100), nullable=True))
    op.add_column("chat_history", sa.Column("retrieval_trace", sa.JSON(), nullable=True))
    op.add_column("chat_history", sa.Column("citations", sa.JSON(), nullable=True))
    op.add_column("chat_history", sa.Column("confidence_score", sa.Float(), nullable=True))
    op.add_column("chat_history", sa.Column("hallucination_risk", sa.Float(), nullable=True))
    op.create_index("ix_chat_history_session_id", "chat_history", ["session_id"])
    op.create_index("ix_chat_history_intent", "chat_history", ["intent"])


def downgrade() -> None:
    op.drop_index("ix_chat_history_intent", table_name="chat_history")
    op.drop_index("ix_chat_history_session_id", table_name="chat_history")
    op.drop_column("chat_history", "hallucination_risk")
    op.drop_column("chat_history", "confidence_score")
    op.drop_column("chat_history", "citations")
    op.drop_column("chat_history", "retrieval_trace")
    op.drop_column("chat_history", "intent")
    op.drop_column("chat_history", "session_id")
    op.drop_index("ix_conversation_sessions_user_id", table_name="conversation_sessions")
    op.drop_index("ix_conversation_sessions_session_id", table_name="conversation_sessions")
    op.drop_index("ix_conversation_sessions_id", table_name="conversation_sessions")
    op.drop_table("conversation_sessions")
