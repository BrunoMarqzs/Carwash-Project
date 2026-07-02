import hmac

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from carwash.api.security import create_access_token, get_current_user
from carwash.config import get_required_setting
from carwash.repositories.factory_repo import FactoryRepo
from carwash.services.auth_service import AuthService
from carwash.services.carwash_service import CarWashService

router = APIRouter(prefix="/auth", tags=["auth"])
ADMIN_REGISTRATION_TOKEN = get_required_setting("CARWASH_ADMIN_TOKEN")

carwash_service = CarWashService()
auth_service = AuthService(
    FactoryRepo.get_repository("account"),
    carwash_service.logger,
)


class LoginRequest(BaseModel):
    login: str
    password: str


class RegisterRequest(BaseModel):
    name: str
    birth_date: str
    email: str
    cpf: str
    login: str
    password: str
    role: str = "funcionario"
    admin_token: str | None = None


@router.post("/login")
def login(credentials: LoginRequest):
    ok, msg, account = auth_service.authenticate(
        credentials.login,
        credentials.password,
    )

    if not ok or account is None:
        raise HTTPException(status_code=401, detail=msg)

    user = carwash_service.user_repo.get_by_id(account.user_id)
    token = create_access_token(account.user_id, account.role)

    return {
        "message": msg,
        "token": token,
        "user_id": account.user_id,
        "role": account.role,
        "user": {
            **(user.to_dict() if user else {"user_id": account.user_id}),
            "role": account.role,
        },
    }


@router.post("/register")
def register(account_data: RegisterRequest):
    if account_data.role == "admin" and not hmac.compare_digest(
        account_data.admin_token or "",
        ADMIN_REGISTRATION_TOKEN,
    ):
        raise HTTPException(
            status_code=403,
            detail="Token de administrador invalido.",
        )

    ok, msg = auth_service.validate_account_data(
        account_data.login,
        account_data.password,
        account_data.role,
    )

    if not ok:
        raise HTTPException(status_code=400, detail=msg)

    ok, msg, user = carwash_service.register_user(
        account_data.name,
        account_data.birth_date,
        account_data.email,
        account_data.cpf,
    )

    if not ok or user is None:
        raise HTTPException(status_code=400, detail=msg)

    ok, msg = auth_service.create_account(
        user.user_id,
        account_data.login,
        account_data.password,
        account_data.role,
    )

    if not ok:
        raise HTTPException(status_code=400, detail=msg)

    token = create_access_token(user.user_id, account_data.role)

    return {
        "message": msg,
        "token": token,
        "user_id": user.user_id,
        "role": account_data.role,
        "user": {
            **user.to_dict(),
            "role": account_data.role,
        },
    }


@router.get("/me")
def get_session(current_user: dict = Depends(get_current_user)):
    user = carwash_service.user_repo.get_by_id(current_user["user_id"])

    if user is None:
        raise HTTPException(status_code=404, detail="Usuario nao encontrado.")

    return {
        "user_id": current_user["user_id"],
        "role": current_user["role"],
        "user": {
            **user.to_dict(),
            "role": current_user["role"],
        },
    }
