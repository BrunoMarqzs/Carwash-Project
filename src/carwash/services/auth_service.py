from __future__ import annotations

import hashlib
import hmac
import secrets
from typing import Optional

from carwash.logger.i_logger import ILogger
from carwash.models.account import Account
from carwash.repositories.account_repo import AccountRepo
from carwash.services.validators import validate_login, validate_password_iam_style


class AuthService:
    ITERATIONS = 200_000

    def __init__(self, account_repo: AccountRepo, logger: ILogger):
        self.account_repo = account_repo
        self.logger = logger

    @staticmethod
    def _pbkdf2_hash(password: str, salt_bytes: bytes, iterations: int) -> str:
        digest = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt_bytes,
            iterations,
        )
        return digest.hex()

    def validate_account_data(
        self,
        login: str,
        password: str,
        role: str = "funcionario",
    ) -> tuple[bool, str]:
        if role not in {"admin", "funcionario"}:
            return False, "Perfil de acesso invalido."

        ok, msg = validate_login(login)
        if not ok:
            self.logger.log_warning(
                "Account creation failed: invalid login",
                {"login": login, "reason": msg},
            )
            return False, msg

        ok, msg = validate_password_iam_style(password, login)
        if not ok:
            self.logger.log_warning(
                "Account creation failed: weak password",
                {"login": login, "reason": msg},
            )
            return False, msg

        if self.account_repo.get_by_login(login) is not None:
            self.logger.log_warning(
                "Account creation failed: login already taken",
                {"login": login},
            )
            return False, "Esse login ja existe."

        return True, ""

    def create_account(
        self,
        user_id: str,
        login: str,
        password: str,
        role: str = "funcionario",
    ) -> tuple[bool, str]:
        ok, msg = self.validate_account_data(login, password, role)
        if not ok:
            return False, msg

        salt = secrets.token_bytes(16)
        password_hash = self._pbkdf2_hash(password, salt, self.ITERATIONS)
        account = Account(
            user_id=user_id,
            login=login,
            password_hash=password_hash,
            salt=salt.hex(),
            role=role,
        )
        self.account_repo.add(account)
        self.logger.log_info(
            "Account created",
            {"login": login, "user_id": user_id},
        )
        return True, "Conta criada com sucesso."

    def authenticate(
        self,
        login: str,
        password: str,
    ) -> tuple[bool, str, Optional[Account]]:
        account = self.account_repo.get_by_login((login or "").strip())
        if account is None:
            self.logger.log_warning(
                "Authentication failed: unknown login",
                {"login": login},
            )
            return False, "Login ou senha invalidos.", None

        salt = bytes.fromhex(account.salt)
        test_hash = self._pbkdf2_hash(
            password or "",
            salt,
            self.ITERATIONS,
        )

        if not hmac.compare_digest(test_hash, account.password_hash):
            self.logger.log_warning(
                "Authentication failed: wrong password",
                {"login": login},
            )
            return False, "Login ou senha invalidos.", None

        self.logger.log_info(
            "Authentication successful",
            {"login": login, "user_id": account.user_id},
        )
        return True, "Login realizado.", account
