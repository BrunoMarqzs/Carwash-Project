import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from carwash.api.routes.users import router as users_router
from carwash.api.routes.services import router as services_router
from carwash.api.routes.vehicles import router as vehicles_router
from carwash.api.routes.orders import router as orders_router
from carwash.api.routes.auth import router as auth_router

app = FastAPI(title="CarWash API")

allowed_origins = os.getenv(
    "CARWASH_ALLOWED_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173",
).split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in allowed_origins if origin.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {"message": "API funcionando"}


app.include_router(users_router)
app.include_router(services_router)
app.include_router(vehicles_router)
app.include_router(orders_router)
app.include_router(auth_router)
