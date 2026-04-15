import logging
import smtplib
import ssl
from email.mime.multipart import MIMEMultipart

from app.models.activation_code import ActivationCode
from app.settings.config import settings
from app.settings.email import email_settings

logger = logging.getLogger(__name__)


class EmailService:
    def __init__(self) -> None:
        self.host = email_settings.host
        self.port = email_settings.port
        self.login = email_settings.login
        self.password = email_settings.password
        self.ssl_context = ssl.create_default_context()

    def send_email(self, email: str, activation_code: ActivationCode) -> None:
        message = MIMEMultipart()
        message["From"] = "noreply@example.com"
        message["To"] = email
        message["Subject"] = "Activation Code"
        payload = self._get_message(activation_code)
        message.set_payload(payload)
        self._send_email(message)

    @staticmethod
    def _get_message(activation_code: ActivationCode) -> str:
        message = (
            f"Please activate your account by clicking on the link below: it will expire in 1 minute.\n"
            f"Activation Code link: {settings.EXTERNAL_URL}/users/registration/confirm\n"
            f"Activation Code: {activation_code.activation_code}"
        )

        return message

    def _send_email(self, message: MIMEMultipart) -> None:
        if settings.MOCK_EMAIL:
            # for test purpose we print the message in console
            logger.info(message)
            return

        with smtplib.SMTP(self.host, self.port) as server:
            server.starttls(context=self.ssl_context)
            server.login(self.login, self.password)
            server.send_message(message)
