from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
# from .config import settings
from src.logging_config import setup_logging
# from .database import create_db_and_tables
# from .api import auth, tasks
# from .api.chat_api import router as chat_router
from src.config import settings
from src.database import create_db_and_tables
from src.api import auth, tasks
from src.api.chat_api import router as chat_router


def create_app() -> FastAPI:
    # Setup logging
    setup_logging()

    app = FastAPI(
        title="Todo Full-Stack Web Application API",
        description="API for the Todo application with user authentication and task management",
        version="1.0.0"
    )

    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000", "http://localhost:3001", "http://localhost:3002"],  # In production, replace with specific origins
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include API routes
    from .api import auth, tasks
    from .api.chat_api import router as chat_router
    app.include_router(auth.router, prefix="/api", tags=["Authentication"])
    app.include_router(tasks.router, prefix="/api", tags=["Tasks"])
    app.include_router(chat_router, prefix="/api", tags=["Chat"])

    @app.on_event("startup")
    def on_startup():
        create_db_and_tables()

    @app.get("/")
    def read_root():
        return {"message": "Todo API is running!"}

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "__main__:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug
    )