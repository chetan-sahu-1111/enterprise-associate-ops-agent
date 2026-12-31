from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    UniqueConstraint,
)

from app.database import Base


class PolicyChunkModel(Base):
    __tablename__ = "policy_chunks"

    __table_args__ = (
        UniqueConstraint(
            "source",
            "chunk_index",
            name="uq_policy_source_chunk",
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    content = Column(Text, nullable=False)

    embedding = Column(Vector(384), nullable=False)

    source = Column(String(500), nullable=False)

    file_name = Column(String(255), nullable=False)

    file_type = Column(String(50), nullable=False)

    chunk_index = Column(Integer, nullable=False)

    country = Column(String(50), nullable=False)

    category = Column(String(50), nullable=False)

    policy_year = Column(Integer, nullable=True)

    policy_version = Column(String(50), nullable=False)

    scope = Column(String(50), nullable=False)
