
from __future__ import annotations

from typing import List, Optional
from carwash.models.service import Service
from carwash.repositories.json_db import JsonDB


class ServiceRepo:
    def __init__(self, db: JsonDB):
        self.db = db

    def add(self, service: Service) -> None:
        self.db.data["services"].append(service.to_dict())
        self.db.save()

    def get_by_id(self, service_id: str) -> Optional[Service]:
        for s in self.db.data["services"]:
            if s["service_id"] == service_id:
                return Service.from_dict(s)
        return None

    def list_all(self) -> List[Service]:
        return [Service.from_dict(s) for s in self.db.data["services"]]
    
    def update(self, service: Service) -> bool:
        for idx, s in enumerate(self.db.data["services"]):
            if s["service_id"] == service.service_id:
                self.db.data["services"][idx] = service.to_dict()
                self.db.save()
                return True

        return False

    def delete(self, service_id: str) -> bool:
        for idx, service in enumerate(self.db.data["services"]):
            if service["service_id"] == service_id:
                del self.db.data["services"][idx]
                self.db.save()
                return True

        return False
