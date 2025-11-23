from domain.aggregates.user import User
from domain.value_objects.email import EmailAddress
from domain.value_objects.password_hash import PasswordHash
from domain.value_objects.user_id import UserId


def main():

    user = User(UserId("userid"),EmailAddress("holitas@holitas.com"),PasswordHash("holitas"))
    print(user)

if __name__ == "__main__":
    main()
