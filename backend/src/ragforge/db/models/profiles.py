import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKeyConstraint,
    Integer,
    String,
    UniqueConstraint,
    Uuid,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from ragforge.db.base import Base


class EmbeddingProfile(Base):
    __tablename__ = "embedding_profiles"

    __table_args__ = (
        ForeignKeyConstraint(
            ["organization_id", "application_id"],
            [
                "rag_applications.organization_id",
                "rag_applications.id",
            ],
            name="fk_embedding_profiles_application",
            ondelete="CASCADE",
        ),
        UniqueConstraint(
            "organization_id",
            "application_id",
            "id",
            name="uq_embedding_profiles_scope_id",
        ),
        UniqueConstraint(
            "organization_id",
            "application_id",
            "profile_key",
            "version",
            name="uq_embedding_profiles_version",
        ),
        CheckConstraint(
            "version > 0",
            name="valid_version",
        ),
        CheckConstraint(
            "dimensions > 0",
            name="valid_dimensions",
        ),
        CheckConstraint(
            "distance_metric IN ('cosine', 'inner_product', 'l2')",
            name="valid_distance_metric",
        ),
        CheckConstraint(
            "jsonb_typeof(parameters) = 'object'",
            name="parameters_must_be_object",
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

    # Identifies a logical profile across its different versions.
    profile_key: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        nullable=False,
        default=uuid.uuid4,
    )

    version: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=1,
        server_default=text("1"),
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    provider: Mapped[str] = mapped_column(
        String(80),
        nullable=False,
    )

    model: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    dimensions: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    distance_metric: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="cosine",
        server_default=text("'cosine'"),
    )

    normalize_embeddings: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default=text("true"),
    )

    # Provider-specific, non-secret parameters.
    parameters: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
        server_default=text("'{}'::jsonb"),
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )


class GenerationProfile(Base):
    __tablename__ = "generation_profiles"

    __table_args__ = (
        ForeignKeyConstraint(
            ["organization_id", "application_id"],
            [
                "rag_applications.organization_id",
                "rag_applications.id",
            ],
            name="fk_generation_profiles_application",
            ondelete="CASCADE",
        ),
        UniqueConstraint(
            "organization_id",
            "application_id",
            "id",
            name="uq_generation_profiles_scope_id",
        ),
        UniqueConstraint(
            "organization_id",
            "application_id",
            "profile_key",
            "version",
            name="uq_generation_profiles_version",
        ),
        CheckConstraint(
            "version > 0",
            name="valid_version",
        ),
        CheckConstraint(
            "jsonb_typeof(parameters) = 'object'",
            name="parameters_must_be_object",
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

    profile_key: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        nullable=False,
        default=uuid.uuid4,
    )

    version: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=1,
        server_default=text("1"),
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    provider: Mapped[str] = mapped_column(
        String(80),
        nullable=False,
    )

    model: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    # Temperature, top_p, max_output_tokens, etc.
    parameters: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
        server_default=text("'{}'::jsonb"),
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
