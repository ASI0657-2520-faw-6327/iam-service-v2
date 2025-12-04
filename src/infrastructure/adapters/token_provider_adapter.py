import time
from datetime import datetime, timedelta, timezone
from typing import Any, Dict

import jwt

from application.ports.token_provider_port import TokenProviderPort
from domain.value_objects.role import Role
from domain.value_objects.user_id import UserId


class JwtTokenProviderAdapter(TokenProviderPort):
    """
    Implementación de TokenProviderPort usando JWT (PyJWT) con RS256.

    Necesitas:
    - private_key: clave privada PEM (string)
    - public_key: clave pública PEM (string) (opcional para validar internamente)
    - algorithm: RS256
    - access_token_expires_in: segundos de expiración del access token
    - refresh_token_expires_in: segundos de expiración del refresh token
    """

    def __init__(
        self,
        private_key: str,
        public_key: str | None = None,
        algorithm: str = "RS256",
        access_token_expires_in: int = 15 * 60,       # 15 minutos
        refresh_token_expires_in: int = 7 * 24 * 3600 # 7 días
    ) -> None:
        self.private_key = private_key
        self.public_key = public_key
        self.algorithm = algorithm
        self.access_token_expires_in = access_token_expires_in
        self.refresh_token_expires_in = refresh_token_expires_in

    def create_access_token(self, user_id: UserId, roles: set[Role]) -> str:
        now = datetime.now(timezone.utc)
        exp = now + timedelta(seconds=self.access_token_expires_in)

        payload: Dict[str, Any] = {
            "sub": user_id.value,
            "roles" : [ role.value for role in roles ],
            "type": "access",
            "iat": int(now.timestamp()),
            "exp": int(exp.timestamp()),
        }

        encoded = jwt.encode(
            payload,
            self.private_key,
            algorithm=self.algorithm,
        )
        return encoded

    def create_refresh_token(self, user_id: UserId) -> str:
        now = datetime.now(timezone.utc)
        exp = now + timedelta(seconds=self.refresh_token_expires_in)

        payload: Dict[str, Any] = {
            "sub": user_id.value,
            "type": "refresh",
            "iat": int(now.timestamp()),
            "exp": int(exp.timestamp()),
        }

        encoded = jwt.encode(
            payload,
            self.private_key,
            algorithm=self.algorithm,
        )
        return encoded

    def verify_token(self, token: str) -> Dict[str, Any]:
        """
        Verifica un JWT usando la clave pública.
        Solo funciona si se pasa public_key en el constructor.
        """
        if not self.public_key:
            raise RuntimeError("No public key available for token verification")

        try:
            payload = jwt.decode(
                token,
                self.public_key,
                algorithms=[self.algorithm]
            )
            return payload

        except jwt.ExpiredSignatureError:
            raise ValueError("Token expirado")
        except jwt.InvalidTokenError:
            raise ValueError("Token inválido")

