import smtplib
import ssl
import traceback
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.config import get_settings

settings = get_settings()


def send_email_sync(to_email: str, subject: str, html_content: str):
    """
    Синхронная отправка email через SSL (рабочий метод)
    """
    try:
        print(f"🔐 Пытаюсь отправить письмо на {to_email}")
        print(f"📡 SMTP сервер: {settings.smtp_host}:{settings.smtp_port}")
        print(f"👤 SMTP пользователь: {settings.smtp_user}")

        # Создаем письмо
        message = MIMEMultipart("alternative")
        message["Subject"] = subject
        message["From"] = settings.email_from
        message["To"] = to_email

        # Добавляем HTML контент
        html_part = MIMEText(html_content, "html", "utf-8")
        message.attach(html_part)

        # Создаем SSL контекст
        context = ssl.create_default_context()

        print("🔌 Подключаюсь к серверу...")

        # Подключаемся через SSL порт 465
        with smtplib.SMTP_SSL(settings.smtp_host, settings.smtp_port, context=context) as server:
            print("✅ Подключено, логинюсь...")
            server.login(settings.smtp_user, settings.smtp_password)
            print("✅ Логин успешен, отправляю письмо...")
            server.send_message(message)
            print("✅ Письмо отправлено!")

        print(f"✅ Email успешно отправлен на {to_email}")
        return True
    except Exception as e:
        print(f"❌ ОШИБКА отправки email: {e}")
        print(f"📋 Тип ошибки: {type(e).__name__}")
        print(f"🔍 Подробности:")
        traceback.print_exc()
        return False


async def send_password_reset_email(to_email: str, username: str, reset_link: str):
    """
    Отправка письма для сброса пароля
    """
    subject = f"Восстановление пароля - {settings.app_name}"

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
    </head>
    <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
        <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
            <div style="background-color: #4F46E5; color: white; padding: 20px; text-align: center; border-radius: 10px 10px 0 0;">
                <h1 style="margin: 0;">{settings.app_name}</h1>
            </div>

            <div style="background-color: #f9f9f9; padding: 30px; border-radius: 0 0 10px 10px; border: 1px solid #e0e0e0;">
                <h2 style="color: #4F46E5;">Здравствуйте, {username}!</h2>

                <p>Мы получили запрос на восстановление пароля для вашей учетной записи.</p>

                <p>Нажмите на кнопку ниже, чтобы установить новый пароль. Ссылка действительна в течение 1 часа.</p>

                <div style="text-align: center; margin: 30px 0;">
                    <a href="{reset_link}" 
                       style="background-color: #4F46E5; color: white; padding: 12px 30px; text-decoration: none; border-radius: 5px; display: inline-block;">
                        Восстановить пароль
                    </a>
                </div>

                <p>Если вы не запрашивали восстановление пароля, просто проигнорируйте это письмо.</p>

                <hr style="margin: 20px 0; border: none; border-top: 1px solid #e0e0e0;">

                <p style="font-size: 12px; color: #777;">
                    Это автоматическое сообщение, пожалуйста, не отвечайте на него.<br>
                    Если у вас возникли проблемы с кнопкой, скопируйте ссылку в браузер:<br>
                    <a href="{reset_link}" style="color: #4F46E5;">{reset_link}</a>
                </p>
            </div>
        </div>
    </body>
    </html>
    """

    import asyncio
    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(None, send_email_sync, to_email, subject, html_content)
    return result