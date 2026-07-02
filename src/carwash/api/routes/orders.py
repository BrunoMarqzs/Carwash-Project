from typing import List

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from carwash.api.security import get_current_user, require_admin, require_roles
from carwash.services.carwash_service import CarWashService

router = APIRouter()

service = CarWashService()


class OrderCreate(BaseModel):
    user_id: str
    vehicle_plate: str
    service_ids: List[str]


class OrderStatusUpdate(BaseModel):
    status: str


@router.get("/orders")
def get_orders(_current_user: dict = Depends(get_current_user)):
    orders = service.list_orders()
    return [o.to_dict() for o in orders]


@router.post("/orders")
def create_order(
    order: OrderCreate,
    _current_user: dict = Depends(require_roles("admin", "funcionario")),
):
    ok, msg, created_order = service.create_order(
        order.user_id,
        order.vehicle_plate,
        order.service_ids
    )

    if not ok:
        raise HTTPException(status_code=400, detail=msg)

    return {
        "message": msg,
        "order": created_order.to_dict() if created_order else None
    }

@router.delete("/orders/{order_id}")
def delete_order(order_id: str, _current_user: dict = Depends(require_admin)):
    ok, msg = service.delete_order(order_id)

    if not ok:
        raise HTTPException(status_code=404, detail=msg)

    return {"message": msg}


@router.patch("/orders/{order_id}/status")
def update_order_status(
    order_id: str,
    status_data: OrderStatusUpdate,
    _current_user: dict = Depends(require_roles("admin", "funcionario")),
):
    ok, msg, updated_order = service.update_order_status(
        order_id,
        status_data.status
    )

    if not ok:
        raise HTTPException(status_code=400, detail=msg)

    return {
        "message": msg,
        "order": updated_order.to_dict() if updated_order else None
    }
