import bcrypt


from application.ports.password_hasher_port import PasswordHasherPort
from domain.value_objects.password_hash import PasswordHash


class BcryptPasswordHasherAdapter(PasswordHasherPort):
    """
    Implementación de PasswordHasherPort usando bcrypt.

    - hash(raw_password) -> PasswordHash
    - verity(raw_password, password_hash) -> bool

    Ojo: el port tiene un typo 'verity', así que lo respetamos en la firma,
    pero internamente usamos 'verify' si queremos método auxiliar.
    """

    def hash(self, raw_password: str) -> PasswordHash:
        # bcrypt trabaja con bytes
        hashed = bcrypt.hashpw(
            raw_password.encode("utf-8"),
            bcrypt.gensalt(),
        )
        # guardamos como str
        return PasswordHash(hashed.decode("utf-8"))

    def verity(self, raw_password: str, password_hash: PasswordHash) -> bool:
        """
        Verifica si el raw_password coincide con el hash almacenado.
        """
        return bcrypt.checkpw(
            raw_password.encode("utf-8"),
            password_hash.value.encode("utf-8"),
        )
