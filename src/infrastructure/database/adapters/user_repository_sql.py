from sqlalchemy.orm import Session
from sqlalchemy.sql.expression import select
from application.ports.user_repository_port import UserRepositoryPort
from domain.aggregates.user import User
from domain.value_objects import EmailAddress, UserId
from domain.value_objects.password_hash import PasswordHash
from domain.value_objects.role import Role
from infrastructure.database.models.role_model import RoleModel
from infrastructure.database.models.user_model import UserModel

class UserRepositorySQL(UserRepositoryPort):

    def __init__(self, session: Session) -> None:
        self._session = session

    def save(self, user: User) -> None:
        db_user = self._session.get(UserModel, user.user_id.value)

        if db_user is None:
            db_user = self._to_model(user)
            self._session.add(db_user)
        else:
            self._update_model_from_domain(db_user,user)

    def get_by_email(self, email: EmailAddress) -> User | None:
        stmt = select(UserModel).where(UserModel.email == email.value)
        result = self._session.execute(stmt)
        db_user: UserModel | None = result.unique().scalar_one_or_none()

        if db_user is None:
            return None

        return self._to_domain(db_user)


    def get_by_id(self, user_id: UserId) -> User:
        stmt = select(UserModel).where(UserModel.id == user_id.value)
        result = self._session.execute(stmt)

        db_user: UserModel | None = result.unique().scalar_one_or_none()

        if db_user is None:
            raise ValueError(f"User con id {user_id.value} no encontrado.")

        return self._to_domain(db_user)

    
    def _to_model(self, user: User) -> UserModel:
        """
        User (dominio) -> UserModel (ORM) para crear uno nuevo.
        """
        model = UserModel(
            id=user.user_id.value,
            email=user.email.value,
            password_hash=user.password_hash.value,
            email_confirmed=user.email_confirmed,
            email_confirmation_code=user.email_confirmation_code,
        )

        # Asignar roles (si los tiene)
        model.roles = self._load_role_models_from_user(user)

        return model

    def _to_domain(self, model: UserModel) -> User:
        """
        UserModel (ORM) -> User (dominio), incluyendo roles.
        """
        roles_set = {Role(role_model.name) for role_model in model.roles}

        return User(
            user_id=UserId(model.id),
            email=EmailAddress(model.email),
            password_hash=PasswordHash(model.password_hash),
            email_confirmed=model.email_confirmed,
            email_confirmation_code=model.email_confirmation_code,
            roles=roles_set,
        )

    def _load_role_models_from_user(self, user: User) -> list[RoleModel]:
        """
        Dado un User de dominio, carga desde la tabla roles
        los RoleModel correspondientes a cada Role del set.
        Asume que la tabla roles ya tiene filas con name='driver', 'student', etc.
        """
        role_models: list[RoleModel] = []

        for role in user.roles:
            role_model = (
                self._session.query(RoleModel)
                .filter(RoleModel.name == role.value)
                .one()
            )
            role_models.append(role_model)

        return role_models
    
    

    def _update_model_from_domain(self, model: UserModel, user: User) -> None:
        """
        Actualiza un UserModel existente con los datos del aggregate User,
        incluyendo roles.
        """
        model.email = user.email.value
        model.password_hash = user.password_hash.value
        model.email_confirmed = user.email_confirmed
        model.email_confirmation_code = user.email_confirmation_code

        # Actualizar roles:
        model.roles.clear()
        model.roles.extend(self._load_role_models_from_user(user))
        
    
