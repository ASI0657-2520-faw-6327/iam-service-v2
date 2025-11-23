from sqlalchemy import Column, ForeignKey, Integer, String, Table

from infrastructure.database.models.base import Base

user_role_table = Table(
    "user_roles",
    Base.metadata,
    Column("user_id", String(36), ForeignKey("users.id"), primary_key=True),
    Column("role_id", Integer, ForeignKey("roles.id"), primary_key=True)
) 
