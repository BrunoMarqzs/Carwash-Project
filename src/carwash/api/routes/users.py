from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from carwash.api.security import get_current_user, require_admin
from carwash.services.carwash_service import CarWashService

router = APIRouter()

service = CarWashService()


class UserCreate(BaseModel):
    name: str
    birth_date: str
    email: str
    cpf: str

class UserUpdate(BaseModel):
    name: str
    birth_date: str
    email: str


@router.get("/users")
def get_users(_current_user: dict = Depends(get_current_user)):
    users = service.list_users()
    return [u.to_dict() for u in users]


@router.post("/users")
def create_user(user: UserCreate, _current_user: dict = Depends(require_admin)):
    ok, msg, created_user = service.register_user(
        user.name,
        user.birth_date,
        user.email,
        user.cpf
    )


    if not ok:
        raise HTTPException(status_code=400, detail=msg)

    return {
        "message": msg,
        "user": created_user.to_dict() if created_user else None
    }

@router.delete("/users/{user_id}")
def delete_user(user_id: str, _current_user: dict = Depends(require_admin)):
    ok, msg = service.delete_user(user_id)

    if not ok:
        raise HTTPException(status_code=400, detail=msg)

    return {"message": msg}

@router.put("/users/{user_id}")
def update_user(user_id: str, user: UserUpdate, _current_user: dict = Depends(require_admin)):
    ok, msg, updated_user = service.update_user(
        user_id=user_id,
        name=user.name,
        birth_date=user.birth_date,
        email=user.email,
    )

    if not ok:
        raise HTTPException(status_code=400, detail=msg)

    return {
        "message": msg,
        "user": updated_user.to_dict() if updated_user else None
    }

@router.post("/users/{user_id}/undo")
def undo_user_update(user_id: str, _current_user: dict = Depends(require_admin)):
    ok, msg, restored_user = service.undo_last_user_update(user_id)

    if not ok:
        raise HTTPException(status_code=400, detail=msg)

    return {
        "message": msg,
        "user": restored_user.to_dict() if restored_user else None
    }
