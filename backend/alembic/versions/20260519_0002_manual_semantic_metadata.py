"""Add semantic metadata to manuals.

Revision ID: 20260519_0002
Revises: 20260519_0001
Create Date: 2026-05-19
"""
from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "20260519_0002"
down_revision = "20260519_0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("manuals", sa.Column("device_category", sa.String(length=255), nullable=True))
    op.add_column("manuals", sa.Column("semantic_metadata", sa.JSON(), nullable=True))
    op.create_index("ix_manuals_device_category", "manuals", ["device_category"])


def downgrade() -> None:
    op.drop_index("ix_manuals_device_category", table_name="manuals")
    op.drop_column("manuals", "semantic_metadata")
    op.drop_column("manuals", "device_category")
