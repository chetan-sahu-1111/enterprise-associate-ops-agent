from app.database import Base, engine

# Import the model so SQLAlchemy registers its table.
from app.rag.models import PolicyChunkModel  # noqa: F401


def initialize_rag_database() -> None:
    Base.metadata.create_all(bind=engine)
