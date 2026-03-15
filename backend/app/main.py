import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.database import Base, engine
from backend.api.candidate_routes import router as candidate_router
from backend.api.interview_routes import router as interview_router
from backend.app.config import settings


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("ai_interview_platform")


def create_app() -> FastAPI:
    app = FastAPI(title=settings.app_name)

    # CORS for local Streamlit frontends
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(candidate_router)
    app.include_router(interview_router)

    @app.get("/health")
    async def health():
        return {"status": "ok"}

    return app


app = create_app()

# Create tables on startup
Base.metadata.create_all(bind=engine)

