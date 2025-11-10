from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api import auth, properties, chats

app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",
    description="SmartRent API - Property rental and sale platform"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix=settings.API_V1_PREFIX)
app.include_router(properties.router, prefix=settings.API_V1_PREFIX)
app.include_router(chats.router, prefix=settings.API_V1_PREFIX)


@app.get("/")
def root():
    return {"message": "SmartRent API", "version": "1.0.0"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}

