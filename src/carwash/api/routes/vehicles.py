from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from carwash.api.security import get_current_user, require_admin
from carwash.services.carwash_service import CarWashService

router = APIRouter()

service = CarWashService()


class VehicleCreate(BaseModel):
    user_id: str
    plate: str
    model: str
    color: str


class VehicleUpdate(BaseModel):
    user_id: str
    model: str
    color: str


@router.get("/vehicles")
def get_vehicles(_current_user: dict = Depends(get_current_user)):
    vehicles = service.list_vehicles()
    return [v.to_dict() for v in vehicles]


@router.post("/vehicles")
def create_vehicle(vehicle: VehicleCreate, _current_user: dict = Depends(require_admin)):
    ok, msg = service.add_vehicle(
        vehicle.user_id,
        vehicle.plate,
        vehicle.model,
        vehicle.color
    )

    if not ok:
        raise HTTPException(status_code=400, detail=msg)

    return {"message": msg}


@router.put("/vehicles/{plate}")
def update_vehicle(
    plate: str,
    vehicle: VehicleUpdate,
    _current_user: dict = Depends(require_admin),
):
    ok, msg, updated_vehicle = service.update_vehicle(
        plate=plate,
        user_id=vehicle.user_id,
        model=vehicle.model,
        color=vehicle.color
    )

    if not ok:
        raise HTTPException(status_code=400, detail=msg)

    return {
        "message": msg,
        "vehicle": updated_vehicle.to_dict() if updated_vehicle else None
    }


@router.delete("/vehicles/{plate}")
def delete_vehicle(plate: str, _current_user: dict = Depends(require_admin)):
    ok, msg = service.delete_vehicle(plate)

    if not ok:
        raise HTTPException(status_code=400, detail=msg)

    return {"message": msg}
