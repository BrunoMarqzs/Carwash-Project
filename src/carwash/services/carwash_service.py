from __future__ import annotations

from typing import List, Optional

from carwash.models.user import User
from carwash.models.vehicle import Vehicle
from carwash.models.service import Service
from carwash.models.service_order import ServiceOrder

from carwash.repositories.factory_repo import FactoryRepo

from carwash.commands.base_command import Command
from carwash.commands.register_user_command import RegisterUserCommand
from carwash.services.reports.abstract_report import AbstractReport
from carwash.services.reports.html_report import HtmlReport
from carwash.services.reports.txt_report import TxtReport
from carwash.commands.add_vehicle_command import AddVehicleCommand
from carwash.commands.create_order_command import CreateOrderCommand
from carwash.commands.create_service_command import CreateServiceCommand

from carwash.services.validators import (
    validate_non_empty,
    validate_birth_date,
    validate_email,
    validate_cpf_basic,
    clean_cpf,
    validate_plate,
    clean_plate,
)

from carwash.logger.i_logger import ILogger
from carwash.logger.python_logging_adapter import build_python_logging_adapter

from carwash.memento.user_memento import UserMemento, UserCaretaker

from carwash.observer.order_observer import (
    OrderEventPublisher,
    LogOrderObserver,
    SummaryOrderObserver,
)

from carwash.strategy.discount_strategy import (
    DiscountContext,
    IDiscountStrategy,
    NoDiscountStrategy,
)


class CarWashService:
    """
    Business rules (Facade).
    Padroes integrados: Facade, Command, Factory, Memento, Observer, Strategy.
    """

    def __init__(self, logger: Optional[ILogger] = None):
        self.user_repo = FactoryRepo.get_repository("user")
        self.vehicle_repo = FactoryRepo.get_repository("vehicle")
        self.service_repo = FactoryRepo.get_repository("service")
        self.order_repo = FactoryRepo.get_repository("order")
        self.account_repo = FactoryRepo.get_repository("account")

        self.logger = logger or build_python_logging_adapter("carwash")

        self._user_caretaker = UserCaretaker()

        self._order_publisher = OrderEventPublisher()
        self._summary_observer = SummaryOrderObserver()
        self._order_publisher.subscribe(LogOrderObserver(self.logger))
        self._order_publisher.subscribe(self._summary_observer)

        self._discount_ctx = DiscountContext(NoDiscountStrategy())

    # --- Strategy helpers ---

    def set_discount_strategy(self, strategy: IDiscountStrategy) -> None:
        self._discount_ctx.strategy = strategy

    def get_discount_description(self) -> str:
        return self._discount_ctx.strategy.description

    # --- Observer helpers ---

    def get_session_summary(self) -> str:
        return self._summary_observer.summary()

    # --- USERS ---

    def register_user(
        self,
        name: str,
        birth_date: str,
        email: str,
        cpf: str
    ) -> tuple[bool, str, Optional[User]]:
        if not validate_non_empty(name):
            return False, "Nome não pode ser vazio.", None

        if not validate_birth_date(birth_date):
            return False, "Data inválida. Use dd/mm/aaaa.", None

        if not validate_email(email):
            return False, "Email inválido.", None

        if not validate_cpf_basic(cpf):
            return False, "CPF inválido.", None

        cpf_clean = clean_cpf(cpf)
        existing = self.user_repo.get_by_cpf(cpf_clean)

        if existing:
            return True, "Usuário já existia.", existing

        command = RegisterUserCommand(
            user_repo=self.user_repo,
            logger=self.logger,
            name=name.strip(),
            birth_date=birth_date.strip(),
            email=email.strip(),
            cpf_clean=cpf_clean,
        )

        created_user = self._execute(command)

        return True, "Usuário cadastrado com sucesso.", created_user

    def list_users(self) -> List[User]:
        return self.user_repo.list_all()

    def delete_user(self, user_id: str) -> tuple[bool, str]:
        user = self.user_repo.get_by_id(user_id)

        if user is None:
            return False, "Usuário não encontrado."

        if self.vehicle_repo.list_by_user(user_id):
            return False, "Nao e possivel excluir usuario com veiculo cadastrado."

        if self.order_repo.list_by_user(user_id):
            return False, "Nao e possivel excluir usuario com ordem de servico."

        self.user_repo.delete(user_id)

        self.logger.log_info(
            "User deleted",
            {"user_id": user_id}
        )

        return True, "Usuário removido com sucesso."

    def update_user(
        self,
        user_id: str,
        name: Optional[str] = None,
        birth_date: Optional[str] = None,
        email: Optional[str] = None,
    ) -> tuple[bool, str, Optional[User]]:
        current = self.user_repo.get_by_id(user_id)

        if current is None:
            return False, "Usuário não encontrado.", None

        new_name = name.strip() if name else current.name
        new_birth_date = birth_date.strip() if birth_date else current.birth_date
        new_email = email.strip() if email else current.email

        if name and not validate_non_empty(new_name):
            return False, "Nome não pode ser vazio.", None

        if birth_date and not validate_birth_date(new_birth_date):
            return False, "Data inválida. Use dd/mm/aaaa.", None

        if email and not validate_email(new_email):
            return False, "Email inválido.", None

        self._user_caretaker.save(user_id, UserMemento(current.to_dict()))

        updated = User(
            user_id=current.user_id,
            name=new_name,
            birth_date=new_birth_date,
            email=new_email,
            cpf=current.cpf,
        )

        self.user_repo.update(updated)

        self.logger.log_info(
            "User updated",
            {"user_id": user_id}
        )

        return True, "Usuário atualizado com sucesso.", updated

    def undo_last_user_update(
        self,
        user_id: str
    ) -> tuple[bool, str, Optional[User]]:
        memento = self._user_caretaker.restore(user_id)

        if memento is None:
            return False, "Nenhuma atualização anterior para desfazer.", None

        restored = User.from_dict(memento.get_state())

        self.user_repo.update(restored)

        self.logger.log_info(
            "User update undone via Memento",
            {"user_id": user_id}
        )

        return True, "Atualização desfeita com sucesso.", restored

    def has_undo_snapshot(self, user_id: str) -> bool:
        return self._user_caretaker.has_snapshot(user_id)

    # --- VEHICLES ---

    def add_vehicle(
        self,
        user_id: str,
        plate: str,
        model: str,
        color: str
    ) -> tuple[bool, str]:
        if self.user_repo.get_by_id(user_id) is None:
            return False, "Usuario nao encontrado."

        if not validate_plate(plate):
            self.logger.log_warning(
                "Vehicle registration validation failed",
                {
                    "reason": "invalid plate",
                    "value": plate,
                    "user_id": user_id,
                }
            )
            return False, "Placa inválida."

        if not validate_non_empty(model):
            self.logger.log_warning(
                "Vehicle registration validation failed",
                {
                    "reason": "empty model",
                    "user_id": user_id,
                }
            )
            return False, "Modelo não pode ser vazio."

        if not validate_non_empty(color):
            self.logger.log_warning(
                "Vehicle registration validation failed",
                {
                    "reason": "empty color",
                    "user_id": user_id,
                }
            )
            return False, "Cor não pode ser vazia."

        plate_u = clean_plate(plate)

        if self.vehicle_repo.get_by_plate(plate_u) is not None:
            self.logger.log_warning(
                "Vehicle plate already exists",
                {
                    "plate": plate_u,
                    "user_id": user_id,
                }
            )
            return False, "Já existe um veículo cadastrado com essa placa."

        command = AddVehicleCommand(
            vehicle_repo=self.vehicle_repo,
            logger=self.logger,
            plate=plate_u,
            model=model.strip(),
            color=color.strip(),
            owner_user_id=user_id,
        )

        self._execute(command)

        return True, "Veículo cadastrado com sucesso."

    def list_vehicles(self) -> List[Vehicle]:
        return self.vehicle_repo.list_all()

    def list_vehicles_by_user(self, user_id: str) -> List[Vehicle]:
        return self.vehicle_repo.list_by_user(user_id)

    def update_vehicle(
        self,
        plate: str,
        user_id: str,
        model: str,
        color: str
    ) -> tuple[bool, str, Optional[Vehicle]]:
        plate_u = clean_plate(plate)
        current = self.vehicle_repo.get_by_plate(plate_u)

        if current is None:
            return False, "Veiculo nao encontrado.", None

        if self.user_repo.get_by_id(user_id) is None:
            return False, "Usuario nao encontrado.", None

        if not validate_non_empty(model):
            return False, "Modelo nao pode ser vazio.", None

        if not validate_non_empty(color):
            return False, "Cor nao pode ser vazia.", None

        if current.owner_user_id != user_id and self.order_repo.list_by_vehicle_plate(plate_u):
            return False, "Nao e possivel trocar o dono de veiculo com ordem de servico.", None

        updated = Vehicle(
            plate=current.plate,
            model=model.strip(),
            color=color.strip(),
            owner_user_id=user_id,
        )

        self.vehicle_repo.update(updated)

        self.logger.log_info(
            "Vehicle updated",
            {"plate": plate_u}
        )

        return True, "Veiculo atualizado com sucesso.", updated

    def delete_vehicle(self, plate: str) -> tuple[bool, str]:
        plate_u = clean_plate(plate)
        vehicle = self.vehicle_repo.get_by_plate(plate_u)

        if vehicle is None:
            return False, "Veiculo nao encontrado."

        if self.order_repo.list_by_vehicle_plate(plate_u):
            return False, "Nao e possivel excluir veiculo usado em ordem de servico."

        self.vehicle_repo.delete(plate_u)

        self.logger.log_info(
            "Vehicle deleted",
            {"plate": plate_u}
        )

        return True, "Veiculo removido com sucesso."

    # --- SERVICES ---

    def create_service(
        self,
        name: str,
        price_brl: float
    ) -> tuple[bool, str, Optional[Service]]:
        if not validate_non_empty(name):
            self.logger.log_warning(
                "Service creation validation failed",
                {"reason": "empty name"}
            )
            return False, "Nome do serviço não pode ser vazio.", None

        if price_brl <= 0:
            self.logger.log_warning(
                "Service creation validation failed",
                {
                    "reason": "invalid price",
                    "value": price_brl,
                }
            )
            return False, "Preço deve ser maior que zero.", None

        command = CreateServiceCommand(
            service_repo=self.service_repo,
            logger=self.logger,
            name=name.strip(),
            price_brl=price_brl,
        )

        service = self._execute(command)

        return True, "Serviço cadastrado.", service

    def list_services(self) -> List[Service]:
        return self.service_repo.list_all()

    def update_service(
        self,
        service_id: str,
        name: str,
        price_brl: float
    ) -> tuple[bool, str, Optional[Service]]:
        current = self.service_repo.get_by_id(service_id)

        if current is None:
            return False, "Serviço não encontrado.", None

        if not validate_non_empty(name):
            return False, "Nome do serviço não pode ser vazio.", None

        if price_brl <= 0:
            return False, "Preço deve ser maior que zero.", None

        updated = Service(
            service_id=current.service_id,
            name=name.strip(),
            price_brl=price_brl,
        )

        self.service_repo.update(updated)

        self.logger.log_info(
            "Service updated",
            {"service_id": service_id}
        )

        return True, "Serviço atualizado com sucesso.", updated

    def delete_service(self, service_id: str) -> tuple[bool, str]:
        service = self.service_repo.get_by_id(service_id)

        if service is None:
            return False, "Serviço não encontrado."

        if self.order_repo.list_by_service_id(service_id):
            return False, "Nao e possivel excluir servico usado em ordem de servico."

        self.service_repo.delete(service_id)

        self.logger.log_info(
            "Service deleted",
            {"service_id": service_id}
        )

        return True, "Serviço removido com sucesso."

    # --- ORDERS ---

    def create_order(
        self,
        user_id: str,
        vehicle_plate: str,
        service_ids: List[str]
    ) -> tuple[bool, str, Optional[ServiceOrder]]:
        plate_u = clean_plate(vehicle_plate)

        if not service_ids:
            self.logger.log_warning(
                "Order failed: no services selected",
                {"user_id": user_id}
            )
            return False, "Selecione pelo menos 1 serviço.", None

        vehicle = self.vehicle_repo.get_by_plate(plate_u)

        if vehicle is None:
            self.logger.log_warning(
                "Order failed: vehicle not found",
                {"plate": plate_u}
            )
            return False, "Veículo não encontrado.", None

        if vehicle.owner_user_id != user_id:
            self.logger.log_warning(
                "Order failed: ownership mismatch",
                {
                    "plate": plate_u,
                    "user": user_id,
                }
            )
            return False, "Esse veículo não pertence ao usuário logado.", None

        services_found = []
        base_total = 0.0

        for service_id in service_ids:
            service = self.service_repo.get_by_id(service_id)

            if service is None:
                self.logger.log_error(
                    "Order failed: unknown service",
                    {"service_id": service_id}
                )
                return False, f"Serviço não encontrado: {service_id}", None

            services_found.append(service)
            base_total += service.price_brl

        existing_orders = self.order_repo.list_by_user(user_id)

        total = self._discount_ctx.calculate_total(
            base_total,
            existing_orders
        )

        command = CreateOrderCommand(
            order_repo=self.order_repo,
            logger=self.logger,
            user_id=user_id,
            vehicle_plate=vehicle.plate,
            service_ids=[service.service_id for service in services_found],
            total_brl=total,
        )

        order = self._execute(command)

        self._order_publisher.notify_order_created(order)

        return True, "Atendimento (ordem de serviço) criado.", order

    def list_orders(self) -> List[ServiceOrder]:
        return self.order_repo.list_all()

    def delete_order(self, order_id: str) -> tuple[bool, str]:
        order = self.order_repo.get_by_id(order_id)

        if order is None:
            return False, "Ordem não encontrada."

        self.order_repo.delete(order_id)

        self.logger.log_info(
            "Order deleted",
            {"order_id": order_id}
        )

        return True, "Ordem removida com sucesso."

    def update_order_status(
        self,
        order_id: str,
        status: str
    ) -> tuple[bool, str, Optional[ServiceOrder]]:
        order = self.order_repo.get_by_id(order_id)

        if order is None:
            return False, "Ordem nao encontrada.", None

        allowed_statuses = {
            "Aberta",
            "Cancelada",
            "Concluida",
        }

        if status not in allowed_statuses:
            return False, "Status invalido.", None

        updated = ServiceOrder(
            order_id=order.order_id,
            user_id=order.user_id,
            vehicle_plate=order.vehicle_plate,
            service_ids=order.service_ids,
            created_at=order.created_at,
            total_brl=order.total_brl,
            status=status,
        )

        self.order_repo.update(updated)

        self.logger.log_info(
            "Order status updated",
            {
                "order_id": order_id,
                "status": status,
            }
        )

        return True, "Status da ordem atualizado com sucesso.", updated

    # --- REPORTS ---

    def build_report(self, fmt: str) -> AbstractReport:
        kwargs = dict(
            user_repo=self.user_repo,
            order_repo=self.order_repo,
            account_repo=self.account_repo,
            service_repo=self.service_repo,
            logger=self.logger,
        )

        fmt = fmt.strip().lower()

        if fmt == "html":
            return HtmlReport(**kwargs)

        if fmt == "txt":
            return TxtReport(**kwargs)

        raise ValueError(
            f"Formato de relatório desconhecido: '{fmt}'. Use 'html' ou 'txt'."
        )

    def _execute(self, command: Command):
        return command.execute()
