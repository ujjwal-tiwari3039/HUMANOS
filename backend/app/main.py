"""
HUMANOS: An Artificial Civilization Simulation
Main FastAPI Application Entrypoint.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api.routes import router as simulation_router

app = FastAPI(
    title="HUMANOS API",
    description="An Artificial Civilization Simulation Backend API with Autonomous Cognitive Agents and Emergent Social Behaviour.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware for frontend UI connectivity
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(simulation_router)


@app.get("/")
async def root():
    return {
        "project": "HUMANOS",
        "tagline": "An Artificial Civilization Simulation",
        "version": "1.0.0",
        "docs": "/docs",
        "status": "online"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
