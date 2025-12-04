from typing import TYPE_CHECKING
from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from infrastructure.database.models.user_role_model import user_role_table 
from infrastructure.database.models.base import Base

if TYPE_CHECKING:
    from infrastructure.database.models.user_model import UserModel

class RoleModel(Base):
    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)

    users: Mapped[list[UserModel]] = relationship(
        secondary=user_role_table,
        back_populates="roles"
    )
