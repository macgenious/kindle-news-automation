
import os
import ssl
import smtplib
from pathlib import Path
from email.message import EmailMessage
from dotenv import load_dotenv
load_dotenv()


def send_latest_pdf():
    # Obtener credenciales desde las variables de entorno
    sender = os.environ["MAIL_USERNAME"]
    password = os.environ["MAIL_APP_PASSWORD"]
    recipient = os.environ["MAIL_TO"]

    # Buscar los PDF generados
    pdf_files = list(Path(".").glob("noticias_*.pdf"))

    if not pdf_files:
        raise FileNotFoundError("No se ha encontrado ningún PDF.")

    # Seleccionar el PDF más reciente
    pdf_path = max(pdf_files, key=lambda p: p.stat().st_mtime)

    print(f"PDF seleccionado: {pdf_path.name}")

    # Construir el correo
    message = EmailMessage()
    message["From"] = sender
    message["To"] = recipient
    message["Subject"] = f"Noticias diarias - {pdf_path.stem}"
    message.set_content(
        "Buenos días:\n\n"
        "Adjunto encontrarás el PDF con las noticias del día.\n\n"
        "Este correo ha sido generado automáticamente.\n"
    )

    # Adjuntar el PDF
    message.add_attachment(
        pdf_path.read_bytes(),
        maintype="application",
        subtype="pdf",
        filename=pdf_path.name
    )

    # Conectar con Gmail mediante SSL
    context = ssl.create_default_context()

    with smtplib.SMTP_SSL(
        "smtp.gmail.com",
        465,
        context=context
    ) as smtp:
        smtp.login(sender, password)
        smtp.send_message(message)

    print(f"Correo enviado correctamente a: {recipient}")


if __name__ == "__main__":
    send_latest_pdf()
