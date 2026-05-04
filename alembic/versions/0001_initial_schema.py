"""initial schema

Revision ID: 0001
Revises:
Create Date: 2026-05-04
"""
from typing import Sequence

from alembic import op
import sqlalchemy as sa

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.BigInteger(), primary_key=True),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("username", sa.String(100), nullable=False),
        sa.Column("hashed_password", sa.String(255), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("role", sa.String(50), nullable=False, server_default="user"),
        sa.Column("created_on", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("refresh_token", sa.String(512), nullable=True),
        sa.UniqueConstraint("email", name="uq_users_email"),
        sa.UniqueConstraint("username", name="uq_users_username"),
    )
    op.create_index("ix_users_email", "users", ["email"])

    op.create_table(
        "product",
        sa.Column("id", sa.BigInteger(), primary_key=True),
        sa.Column("product_name", sa.String(255), nullable=False),
        sa.Column("created_by", sa.String(100), nullable=False),
        sa.Column("created_on", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("modified_by", sa.String(100), nullable=True),
        sa.Column("modified_on", sa.DateTime(timezone=True), nullable=True),
    )

    op.create_table(
        "item",
        sa.Column("id", sa.BigInteger(), primary_key=True),
        sa.Column(
            "product_id",
            sa.BigInteger(),
            sa.ForeignKey("product.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.CheckConstraint("quantity >= 0", name="ck_item_quantity_non_negative"),
    )
    op.create_index("idx_item_product_id", "item", ["product_id"])


def downgrade() -> None:
    op.drop_table("item")
    op.drop_table("product")
    op.drop_table("users")
