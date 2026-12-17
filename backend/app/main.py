from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import CORS_ORIGINS
from app.database.session import Base, engine
from app.api.parcels import router as parcels_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Parcel Management API",
    description="Parcel tracking API with PostgreSQL and Redis caching.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(parcels_router)

@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}
