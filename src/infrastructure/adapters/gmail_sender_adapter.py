import smtplib
from email.mime.text import MIMEText
from email.utils import formataddr

from application.ports.email_sender_port import EmailSenderPort
from domain.value_objects.email import EmailAddress


class GmailEmailSenderAdapter(EmailSenderPort):
    """
    Implementación de EmailSenderPort apuntando a Mailhog (SMTP en Docker).

    - host: normalmente "localhost"
    - port: 1025 (según docker-compose)
    """

    def __init__(
        self, username: str, password: str, from_name: str = "IAM Service"
    ) -> None:
        self.host = "smtp.gmail.com"
        self.port = 587
        self.username = username
        self.password = password
        self.from_email = username
        self.from_name = from_name

    def send_confirmation_email(self, to: EmailAddress, code: str) -> None:
        subject = "Confirma tu email"
        body = (
            f"Hola,\n\n"
            f"Gracias por registrarte en IAM Service.\n"
            f"Usa este código para confirmar tu email:\n\n"
            f"{code}\n\n"
            f"Si tú no iniciaste este proceso, ignora este mensaje."
        )

        msg = MIMEText(body, _charset="utf-8")
        msg["Subject"] = subject
        msg["From"] = formataddr((self.from_name, self.from_email))
        msg["To"] = to.value

        # Con Mailhog no necesitamos TLS ni autenticación
        with smtplib.SMTP(self.host, self.port) as server:
            server.ehlo()
            server.starttls()
            server.ehlo()
            server.login(self.username, self.password)
            server.send_message(msg)
