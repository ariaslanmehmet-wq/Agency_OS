"""
Agency OS V3.0 — E-posta Gönderim Skill'i
============================================
SMTP üzerinden e-posta gönderir.
Sandbox modunda tüm mailler proje sahibine yönlendirilir.
Sales ajanı tarafından kullanılır.
"""

import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from crewai.tools import tool
from config.settings import Settings


@tool("Send Email")
def send_email(to_email: str, subject: str, body: str) -> str:
    """
    Potansiyel müşterilere e-posta gönderir.
    Kullanım: to_email (alıcı), subject (konu), body (e-posta içeriği)
    Sandbox modunda tüm mailler proje sahibine yönlendirilir.
    Stripe yapılandırılmışsa ödeme bilgisi otomatik eklenir.
    """
    sender_email = Settings.SMTP_EMAIL
    sender_password = Settings.SMTP_PASSWORD

    # Stripe yapılandırılmışsa ödeme bilgisi ekle
    if Settings.STRIPE_SECRET_KEY:
        body += (
            "\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            "💳 Projenizi hemen başlatmak için ödeme linkimizi kullanabilirsiniz.\n"
            "Ödeme sonrası proje kodlarınız otomatik olarak teslim edilecektir.\n"
            "(Ödeme linki satış temsilciniz tarafından ayrıca iletilecektir.)\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
        )

    # Simülasyon Modu: SMTP ayarlanmamışsa konsola yaz
    if not sender_email or sender_email == "sizin.email@gmail.com":
        print(f"\n[SİMÜLASYON] E-posta gönderildi varsayılıyor.\n"
              f"Kime: {to_email}\nKonu: {subject}\nMetin: {body[:80]}...\n")
        return f"Simülasyon Başarılı: '{to_email}' adresine e-posta gönderilmiş gibi kaydedildi."

    # Sandbox Modu: Gerçek firmalar yerine kendi adresimize gönder
    original_to = to_email
    if Settings.EMAIL_SANDBOX_MODE:
        sandbox_email = sender_email
        actual_body = (
            f"[SANDBOX TEST MODU]\n"
            f"Bu e-posta aslında {original_to} adresine gönderilmek üzere hazırlanmıştır.\n"
            f"-------------------------------------------------\n\n{body}"
        )
        actual_to = sandbox_email
        actual_subject = f"[TEST] {subject}"
    else:
        actual_body = body
        actual_to = to_email
        actual_subject = subject

    try:
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = actual_to
        msg['Subject'] = actual_subject
        msg.attach(MIMEText(actual_body, 'plain', 'utf-8'))

        server = smtplib.SMTP(Settings.SMTP_HOST, Settings.SMTP_PORT)
        server.starttls()
        server.login(sender_email, sender_password)
        server.send_message(msg)
        server.quit()

        if Settings.EMAIL_SANDBOX_MODE:
            return (f"Başarılı: '{original_to}' adresi için hazırlanan e-posta "
                    f"güvenli test (Sandbox) gereği '{actual_to}' adresine iletildi.")
        else:
            return f"Başarılı: '{to_email}' adresine e-posta gönderildi."

    except Exception as e:
        return f"Hata: E-posta gönderilemedi. Detay: {str(e)}"
