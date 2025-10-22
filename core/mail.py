import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from jinja2 import Environment, FileSystemLoader
from pathlib import Path
from config.mail import MAIL_CONFIG
from core.logger import log

TEMPLATES_DIR = Path(__file__).parent.parent.parent / "resources"
jinja_env = Environment(loader=FileSystemLoader(TEMPLATES_DIR))


class Mail:
    def __init__(self):
        self._to = []
        self._cc = []
        self._bcc = []
        self._subject = None
        self._body = None
        self._template = None
        self._context = None
        self._html = False
        self._attachments = []

    # -----------------
    # Fluent methods
    # -----------------
    @classmethod
    def to(cls, email: str):
        instance = cls()
        instance._to.append(email)
        return instance

    def cc(self, email: str):
        self._cc.append(email)
        return self

    def bcc(self, email: str):
        self._bcc.append(email)
        return self

    def subject(self, subject: str):
        self._subject = subject
        return self

    def body(self, body: str, html: bool = False):
        self._body = body
        self._html = html
        return self

    def template(self, template_name: str, context: dict = None):
        self._template = template_name
        self._context = context
        self._html = True
        return self

    def attach(self, file_path: str, filename: str = None):
        self._attachments.append({"path": file_path, "name": filename})
        return self

    # -----------------
    # Send method
    # -----------------
    def send(self):
        if not self._to or not self._subject:
            log.error("Recipient email and subject are required.")
            return False

        # Determine body
        if self._template:
            try:
                template = jinja_env.get_template(self._template)
                body_content = template.render(**(self._context or {}))
            except Exception as e:
                log.error(f"Template rendering error: {str(e)}")
                return False
        elif self._body:
            body_content = self._body
        else:
            log.error("No body or template provided for email.")
            return False

        driver = MAIL_CONFIG["driver"].lower()

        if driver == "smtp":
            return self._send_smtp(body_content)
        else:
            log.error(f"Mail driver {driver} not supported")
            return False

    # ----------------------
    # SMTP Driver
    # ----------------------
    def _send_smtp(self, body_content):
        try:
            msg = MIMEMultipart()
            msg['From'] = f"{MAIL_CONFIG['from_name']} <{MAIL_CONFIG['from_email']}>"
            msg['To'] = ", ".join(self._to)
            msg['Cc'] = ", ".join(self._cc) if self._cc else ""
            msg['Bcc'] = ", ".join(self._bcc) if self._bcc else ""
            msg['Subject'] = self._subject
            msg.attach(MIMEText(body_content, 'html' if self._html else 'plain'))

            # Attach files
            for attachment in self._attachments:
                path = attachment["path"]
                name = attachment["name"] or Path(path).name
                with open(path, "rb") as f:
                    part = MIMEBase('application', 'octet-stream')
                    part.set_payload(f.read())
                    encoders.encode_base64(part)
                    part.add_header('Content-Disposition', f'attachment; filename="{name}"')
                    msg.attach(part)

            smtp_conf = MAIL_CONFIG["smtp"]
            with smtplib.SMTP(smtp_conf["host"], smtp_conf["port"]) as server:
                if smtp_conf["encryption"].lower() == "tls":
                    server.starttls()
                if smtp_conf["username"] and smtp_conf["password"]:
                    server.login(smtp_conf["username"], smtp_conf["password"])
                server.send_message(msg)

            log.info(f"SMTP email sent to {self._to}")
            return True
        except Exception as e:
            log.error(f"SMTP send failed: {str(e)}")
            return False
