from sqlmodel import SQLModel, create_engine, Session
from typing import Generator
from src.config import settings

DATABASE_URL = settings.database_url

engine = create_engine(
    DATABASE_URL,
    echo=True,
    pool_pre_ping=True,      # VERY IMPORTANT
    pool_recycle=300         # optional but good
)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session



# from sqlmodel import SQLModel, create_engine, Session
# from typing import Generator
# from src.config import settings

# DATABASE_URL = settings.database_url

# engine = create_engine(DATABASE_URL, echo=True)


# def create_db_and_tables():
#     SQLModel.metadata.create_all(engine)


# def get_session() -> Generator[Session, None, None]:
#     with Session(engine) as session:
#         yield session


# # database.py
# from sqlmodel import SQLModel, create_engine, Session
# from typing import Generator
# from .config import settings

# # Import all models here once
# from .models_phase3.conversation import Conversation
# from .agents.todo_chat_agent import TodoChatAgent  # if it has models

# DATABASE_URL = settings.database_url

# engine = create_engine(DATABASE_URL, echo=True)

# def create_db_and_tables():
#     SQLModel.metadata.create_all(engine)

# def get_session() -> Generator[Session, None, None]:
#     with Session(engine) as session:
#         yield session
