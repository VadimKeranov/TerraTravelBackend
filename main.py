from fastapi import FastAPI
from app.core.database import engine
from app.models.base import Base
from fastapi.middleware.cors import CORSMiddleware

from app.models.country import Country
from app.models.user import User
from app.routes import country, auth, pois, users

app = FastAPI(title="TerraTravel API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(country.router, prefix="/api", tags=["Countries"])
app.include_router(auth.router, prefix="/api/auth", tags=["Auth"])
app.include_router(pois.router, prefix="/api/pois", tags=["Points of Interest"])

app.include_router(users.router, prefix="/api/users", tags=["Users"])
@app.get("/health")
async def health_check():
    return {"status": "ok"}