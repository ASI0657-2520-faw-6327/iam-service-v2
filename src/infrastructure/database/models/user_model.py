from typing import TYPE_CHECKING
from sqlalchemy import Boolean, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from infrastructure.database.models.user_role_model import user_role_table
from infrastructure.database.models.base import Base

if TYPE_CHECKING:
    from infrastructure.database.models.role_model import RoleModel

class UserModel(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    email_confirmed: Mapped[bool] = mapped_column(
        Boolean, 
        default=False, 
        nullable=False
    )
    email_confirmation_code: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

    roles: Mapped[list[RoleModel]] = relationship(
        secondary=user_role_table,
        back_populates="users",
        lazy="joined"
    )
    

