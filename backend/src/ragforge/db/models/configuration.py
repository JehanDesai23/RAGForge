import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKeyConstraint,
    Index,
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


class RAGConfigurationRevision(Base):
    __tablename__ = "rag_configuration_revisions"

    __table_args__ = (
        ForeignKeyConstraint(
            ["organization_id", "application_id"],
            [
                "rag_applications.organization_id",
                "rag_applications.id",
            ],
            name="fk_configuration_revisions_application",
            ondelete="CASCADE",
        ),
        ForeignKeyConstraint(
            [
                "organization_id",
                "application_id",
                "embedding_profile_id",
            ],
            [
                "embedding_profiles.organization_id",
                "embedding_profiles.application_id",
                "embedding_profiles.id",
            ],
            name="fk_configuration_revisions_embedding_profile",
            ondelete="RESTRICT",
        ),
        ForeignKeyConstraint(
            [
                "organization_id",
                "application_id",
                "generation_profile_id",
            ],
            [
                "generation_profiles.organization_id",
                "generation_profiles.application_id",
                "generation_profiles.id",
            ],
            name="fk_configuration_revisions_generation_profile",
            ondelete="RESTRICT",
        ),
        UniqueConstraint(
            "organization_id",
            "application_id",
            "revision",
            name="uq_configuration_revisions_app_revision",
        ),
        UniqueConstraint(
            "organization_id",
            "application_id",
            "id",
            name="uq_configuration_revisions_scope_id",
        ),
        CheckConstraint(
            "revision > 0",
            name="valid_revision",
        ),
        CheckConstraint(
            "schema_version > 0",
            name="valid_schema_version",
        ),
        CheckConstraint(
            "jsonb_typeof(configuration) = 'object'",
            name="configuration_must_be_object",
        ),
        Index(
            "ix_configuration_revisions_embedding_profile",
            "organization_id",
            "application_id",
            "embedding_profile_id",
        ),
        Index(
            "ix_configuration_revisions_generation_profile",
            "organization_id",
            "application_id",
            "generation_profile_id",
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

    revision: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    embedding_profile_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        nullable=False,
    )

    generation_profile_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        nullable=False,
    )

    schema_version: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=1,
        server_default=text("1"),
    )

    # Chunking, retrieval, fusion, reranking, context settings, etc.
    configuration: Mapped[dict[str, Any]] = mapped_column(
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


class ConfigurationValidationRun(Base):
    __tablename__ = "configuration_validation_runs"

    __table_args__ = (
        ForeignKeyConstraint(
            [
                "organization_id",
                "application_id",
                "configuration_revision_id",
            ],
            [
                "rag_configuration_revisions.organization_id",
                "rag_configuration_revisions.application_id",
                "rag_configuration_revisions.id",
            ],
            name="fk_validation_runs_configuration_revision",
            ondelete="CASCADE",
        ),
        CheckConstraint(
            "status IN ('running', 'passed', 'failed', 'cancelled')",
            name="valid_status",
        ),
        CheckConstraint(
            "jsonb_typeof(result) = 'object'",
            name="result_must_be_object",
        ),
        Index(
            "ix_validation_runs_revision_started",
            "organization_id",
            "application_id",
            "configuration_revision_id",
            "started_at",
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

    configuration_revision_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        nullable=False,
    )

    validator_version: Mapped[str] = mapped_column(
        String(80),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="running",
        server_default=text("'running'"),
    )

    result: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
        server_default=text("'{}'::jsonb"),
    )

    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
