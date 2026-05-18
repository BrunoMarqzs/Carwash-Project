from __future__ import annotations

import json
import os
import sqlite3
from typing import Any, Dict, Iterable

from carwash.repositories.json_db import DEFAULT_DB


class SQLiteDB:
    def __init__(self, path: str, seed_json_path: str | None = None):
        self.path = path
        self.seed_json_path = seed_json_path
        self._data: Dict[str, Any] = {}

    def load(self) -> Dict[str, Any]:
        os.makedirs(os.path.dirname(self.path), exist_ok=True)

        with self._connect() as conn:
            self._create_schema(conn)

            if self._is_empty(conn) and self.seed_json_path:
                self._seed_from_json(conn, self.seed_json_path)

            self._data = {
                "users": [dict(row) for row in conn.execute("SELECT * FROM users")],
                "vehicles": [dict(row) for row in conn.execute("SELECT * FROM vehicles")],
                "services": [dict(row) for row in conn.execute("SELECT * FROM services")],
                "orders": self._load_orders(conn),
                "accounts": [dict(row) for row in conn.execute("SELECT * FROM accounts")],
            }

        for key, value in DEFAULT_DB.items():
            self._data.setdefault(key, value if not isinstance(value, list) else [])

        return self._data

    def save(self) -> None:
        with self._connect() as conn:
            self._create_schema(conn)
            conn.execute("BEGIN")
            self._replace_table(conn, "users", self._data["users"])
            self._replace_table(conn, "vehicles", self._data["vehicles"])
            self._replace_table(conn, "services", self._data["services"])
            self._replace_orders(conn, self._data["orders"])
            self._replace_table(conn, "accounts", self._data["accounts"])
            conn.commit()

    @property
    def data(self) -> Dict[str, Any]:
        return self._data

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        return conn

    def _create_schema(self, conn: sqlite3.Connection) -> None:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                user_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                birth_date TEXT NOT NULL,
                email TEXT NOT NULL,
                cpf TEXT NOT NULL UNIQUE
            );

            CREATE TABLE IF NOT EXISTS vehicles (
                plate TEXT PRIMARY KEY,
                model TEXT NOT NULL,
                color TEXT NOT NULL,
                owner_user_id TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS services (
                service_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                price_brl REAL NOT NULL
            );

            CREATE TABLE IF NOT EXISTS orders (
                order_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                vehicle_plate TEXT NOT NULL,
                service_ids TEXT NOT NULL,
                created_at TEXT NOT NULL,
                total_brl REAL NOT NULL,
                status TEXT NOT NULL DEFAULT 'Aberta'
            );

            CREATE TABLE IF NOT EXISTS accounts (
                user_id TEXT PRIMARY KEY,
                login TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'admin'
            );
            """
        )
        self._ensure_column(conn, "accounts", "role", "TEXT NOT NULL DEFAULT 'admin'")

    def _ensure_column(
        self,
        conn: sqlite3.Connection,
        table: str,
        column: str,
        definition: str,
    ) -> None:
        columns = {
            row["name"]
            for row in conn.execute(f"PRAGMA table_info({table})")
        }

        if column not in columns:
            conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")

    def _is_empty(self, conn: sqlite3.Connection) -> bool:
        tables = ["users", "vehicles", "services", "orders", "accounts"]
        for table in tables:
            count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            if count:
                return False
        return True

    def _seed_from_json(self, conn: sqlite3.Connection, json_path: str) -> None:
        if not os.path.exists(json_path):
            return

        with open(json_path, "r", encoding="utf-8") as file:
            seed_data = json.load(file)

        self._data = {
            key: seed_data.get(key, [])
            for key in DEFAULT_DB.keys()
        }
        self._replace_table(conn, "users", self._data["users"])
        self._replace_table(conn, "vehicles", self._data["vehicles"])
        self._replace_table(conn, "services", self._data["services"])
        self._replace_orders(conn, self._data["orders"])
        self._replace_table(conn, "accounts", self._data["accounts"])
        conn.commit()

    def _load_orders(self, conn: sqlite3.Connection) -> list[dict[str, Any]]:
        orders = []

        for row in conn.execute("SELECT * FROM orders"):
            order = dict(row)
            order["service_ids"] = json.loads(order["service_ids"])
            orders.append(order)

        return orders

    def _replace_table(
        self,
        conn: sqlite3.Connection,
        table: str,
        rows: Iterable[dict[str, Any]],
    ) -> None:
        conn.execute(f"DELETE FROM {table}")

        for row in rows:
            columns = list(row.keys())
            if table == "accounts" and "role" not in row:
                row = {**row, "role": "admin"}
                columns = list(row.keys())
            placeholders = ", ".join("?" for _ in columns)
            column_names = ", ".join(columns)
            values = [row[column] for column in columns]
            conn.execute(
                f"INSERT INTO {table} ({column_names}) VALUES ({placeholders})",
                values,
            )

    def _replace_orders(
        self,
        conn: sqlite3.Connection,
        rows: Iterable[dict[str, Any]],
    ) -> None:
        conn.execute("DELETE FROM orders")

        for row in rows:
            conn.execute(
                """
                INSERT INTO orders (
                    order_id,
                    user_id,
                    vehicle_plate,
                    service_ids,
                    created_at,
                    total_brl,
                    status
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    row["order_id"],
                    row["user_id"],
                    row["vehicle_plate"],
                    json.dumps(row.get("service_ids", []), ensure_ascii=False),
                    row["created_at"],
                    float(row["total_brl"]),
                    row.get("status", "Aberta"),
                ),
            )
