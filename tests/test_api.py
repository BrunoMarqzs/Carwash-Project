import os
import sys
import tempfile
import unittest

from fastapi.testclient import TestClient


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(PROJECT_ROOT, "src")

if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from carwash.repositories.factory_repo import FactoryRepo
from carwash.repositories.sqlite_db import SQLiteDB


class CarWashApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp_dir = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.db = SQLiteDB(os.path.join(cls.temp_dir.name, "test.sqlite3"))
        cls.db.load()
        FactoryRepo._db = cls.db

        from carwash.api.main import app

        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls):
        cls.client.close()
        FactoryRepo._db = None
        cls.temp_dir.cleanup()

    def setUp(self):
        for collection in self.db.data.values():
            collection.clear()
        self.db.save()

    def register(self, role="funcionario", login="operador", admin_token=None):
        payload = {
            "name": "Bruno Teste",
            "birth_date": "10/05/1990",
            "email": f"{login}@example.com",
            "cpf": "12345678901",
            "login": login,
            "password": "SenhaForte!123",
            "role": role,
        }

        if admin_token is not None:
            payload["admin_token"] = admin_token

        response = self.client.post(
            "/auth/register",
            json=payload,
        )
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    @staticmethod
    def auth_headers(token):
        return {"Authorization": f"Bearer {token}"}

    def test_health_and_openapi_are_available(self):
        health = self.client.get("/")
        openapi = self.client.get("/openapi.json")

        self.assertEqual(health.status_code, 200)
        self.assertEqual(health.json(), {"message": "API funcionando"})
        self.assertEqual(openapi.status_code, 200)
        self.assertIn("/auth/login", openapi.json()["paths"])

    def test_protected_route_requires_token(self):
        response = self.client.get("/users")

        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["detail"], "Token de acesso ausente.")

    def test_register_login_and_restore_session(self):
        registration = self.register()
        token = registration["token"]

        session = self.client.get(
            "/auth/me",
            headers=self.auth_headers(token),
        )
        login = self.client.post(
            "/auth/login",
            json={"login": "operador", "password": "SenhaForte!123"},
        )

        self.assertEqual(session.status_code, 200)
        self.assertEqual(session.json()["user"]["email"], "operador@example.com")
        self.assertEqual(login.status_code, 200)
        self.assertEqual(login.json()["role"], "funcionario")

    def test_employee_cannot_create_administrative_resources(self):
        token = self.register()["token"]

        response = self.client.post(
            "/services",
            headers=self.auth_headers(token),
            json={"name": "Lavagem simples", "price_brl": 45},
        )

        self.assertEqual(response.status_code, 403)

    def test_admin_registration_requires_valid_token(self):
        missing_token = self.client.post(
            "/auth/register",
            json={
                "name": "Admin Sem Token",
                "birth_date": "10/05/1990",
                "email": "admin@example.com",
                "cpf": "98765432100",
                "login": "administrador",
                "password": "SenhaForte!123",
                "role": "admin",
            },
        )
        invalid_token = self.client.post(
            "/auth/register",
            json={
                "name": "Admin Token Invalido",
                "birth_date": "10/05/1990",
                "email": "admin2@example.com",
                "cpf": "98765432101",
                "login": "supervisor",
                "password": "SenhaForte!123",
                "role": "admin",
                "admin_token": "9999",
            },
        )

        self.assertEqual(missing_token.status_code, 403)
        self.assertEqual(invalid_token.status_code, 403)
        self.assertEqual(len(self.db.data["users"]), 0)
        self.assertEqual(len(self.db.data["accounts"]), 0)

    def test_invalid_account_data_does_not_create_orphan_user(self):
        response = self.client.post(
            "/auth/register",
            json={
                "name": "Usuario Incompleto",
                "birth_date": "10/05/1990",
                "email": "incompleto@example.com",
                "cpf": "98765432102",
                "login": "incompleto",
                "password": "fraca",
                "role": "funcionario",
            },
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(len(self.db.data["users"]), 0)
        self.assertEqual(len(self.db.data["accounts"]), 0)

    def test_admin_can_complete_operational_flow(self):
        registration = self.register(
            role="admin",
            login="gestor",
            admin_token="1234",
        )
        token = registration["token"]
        user_id = registration["user_id"]
        headers = self.auth_headers(token)

        service_response = self.client.post(
            "/services",
            headers=headers,
            json={"name": "Lavagem completa", "price_brl": 80},
        )
        self.assertEqual(service_response.status_code, 200, service_response.text)
        service_id = service_response.json()["service"]["service_id"]

        vehicle_response = self.client.post(
            "/vehicles",
            headers=headers,
            json={
                "user_id": user_id,
                "plate": "ABC1D23",
                "model": "Hatch",
                "color": "Prata",
            },
        )
        self.assertEqual(vehicle_response.status_code, 200, vehicle_response.text)

        order_response = self.client.post(
            "/orders",
            headers=headers,
            json={
                "user_id": user_id,
                "vehicle_plate": "ABC1D23",
                "service_ids": [service_id],
            },
        )
        self.assertEqual(order_response.status_code, 200, order_response.text)
        order = order_response.json()["order"]
        self.assertEqual(order["total_brl"], 80)

        status_response = self.client.patch(
            f"/orders/{order['order_id']}/status",
            headers=headers,
            json={"status": "Concluida"},
        )
        self.assertEqual(status_response.status_code, 200, status_response.text)
        self.assertEqual(status_response.json()["order"]["status"], "Concluida")


if __name__ == "__main__":
    unittest.main()
