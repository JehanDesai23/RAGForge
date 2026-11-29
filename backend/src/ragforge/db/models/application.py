import uuid
from datetime import datetime

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    String,
    Text,
    UniqueConstraint,
    Uuid,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from ragforge.db.base import Base


class RAGApplication(Base):
    __tablename__ = "rag_applications"

    __table_args__ = (
        UniqueConstraint(
            "organization_id",
            "slug",
            name="uq_rag_applications_org_slug",
        ),
        UniqueConstraint(
            "organization_id",
            "id",
            name="uq_rag_applications_org_id",
        ),
        CheckConstraint(
            "status IN ('active', 'suspended', 'archived')",
            name="valid_status",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    organization_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
    )

    name: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    slug: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="active",
        server_default=text("'active'"),
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )


class KnowledgeBase(Base):
    __tablename__ = "knowledge_bases"

    __table_args__ = (
        ForeignKeyConstraint(
            ["organization_id", "application_id"],
            [
                "rag_applications.organization_id",
                "rag_applications.id",
            ],
            ondelete="CASCADE",
            name="fk_knowledge_bases_application",
        ),
        UniqueConstraint(
            "organization_id",
            "id",
            name="uq_knowledge_bases_org_id",
        ),
        UniqueConstraint(
            "organization_id",
            "application_id",
            "slug",
            name="uq_knowledge_bases_app_slug",
        ),
        CheckConstraint(
            "status IN ('active', 'archived')",
            name="valid_status",
        ),
        CheckConstraint(
            "change_sequence >= 0",
            name="valid_change_sequence",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    organization_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        nullable=False,
    )

    application_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        nullable=False,
    )

    name: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    slug: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="active",
        server_default=text("'active'"),
    )

    change_sequence: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False,
        default=0,
        server_default=text("0"),
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
