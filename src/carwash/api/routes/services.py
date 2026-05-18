from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from carwash.api.security import get_current_user, require_admin
from carwash.services.carwash_service import CarWashService

router = APIRouter()

service = CarWashService()


class ServiceCreate(BaseModel):
    name: str
    price_brl: float


class ServiceUpdate(BaseModel):
    name: str
    price_brl: float


@router.get("/services")
def get_services(_current_user: dict = Depends(get_current_user)):
    services = service.list_services()
    return [s.to_dict() for s in services]


@router.post("/services")
def create_service(service_data: ServiceCreate, _current_user: dict = Depends(require_admin)):
    ok, msg, created_service = service.create_service(
        service_data.name,
        service_data.price_brl
    )

    if not ok:
        raise HTTPException(status_code=400, detail=msg)

    return {
        "message": msg,
        "service": created_service.to_dict() if created_service else None
    }


@router.put("/services/{service_id}")
def update_service(
    service_id: str,
    service_data: ServiceUpdate,
    _current_user: dict = Depends(require_admin),
):
    ok, msg, updated_service = service.update_service(
        service_id=service_id,
        name=service_data.name,
        price_brl=service_data.price_brl
    )

    if not ok:
        raise HTTPException(status_code=400, detail=msg)

    return {
        "message": msg,
        "service": updated_service.to_dict() if updated_service else None
    }


@router.delete("/services/{service_id}")
def delete_service(service_id: str, _current_user: dict = Depends(require_admin)):
    ok, msg = service.delete_service(service_id)

    if not ok:
        raise HTTPException(status_code=400, detail=msg)

    return {"message": msg}
