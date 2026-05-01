"""
Agency OS V3.0 — İletişim Bilgisi Çıkarma Skill'i
====================================================
Web sitelerinden e-posta adresi ve telefon numarası çıkarır.
Scout ajanı tarafından kullanılır.
"""

import re
import requests
from crewai.tools import tool


@tool("Extract Contact Info")
def extract_contact_info(website_url: str) -> str:
    """
    Bir işletmenin web sitesinden e-posta adresi ve telefon numarası çıkarır.
    Kullanım: website_url (işletmenin web sitesi, örn: 'https://www.ornekvet.com')
    Web sitesinin ana sayfasını ve iletişim sayfasını tarayarak iletişim bilgilerini bulur.
    """
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                          "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }

        if not website_url.startswith("http"):
            website_url = "https://" + website_url

        found_emails = set()
        found_phones = set()
        pages_to_check = [website_url]

        # İletişim sayfası varyasyonları
        contact_paths = ["/iletisim", "/contact", "/contact-us", "/hakkimizda", "/about"]
        base_url = website_url.rstrip("/")
        for path in contact_paths:
            pages_to_check.append(base_url + path)

        for page_url in pages_to_check:
            try:
                response = requests.get(page_url, headers=headers, timeout=10, allow_redirects=True)
                if response.status_code != 200:
                    continue

                content = response.text

                # E-posta adresi çıkarma
                email_pattern = r'[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}'
                emails = re.findall(email_pattern, content)
                noise_patterns = ['example.com', 'sentry.io', 'wixpress', 'placeholder',
                                  '.png', '.jpg', '.css', '.js']
                for email in emails:
                    if not any(noise in email.lower() for noise in noise_patterns):
                        found_emails.add(email.lower())

                # Telefon numarası çıkarma (Türkiye formatları)
                phone_patterns = [
                    r'(?:\+90|0)[\s\-]?(?:\(?\d{3}\)?[\s\-]?\d{3}[\s\-]?\d{2}[\s\-]?\d{2})',
                    r'\d{3}[\s\-]\d{3}[\s\-]\d{2}[\s\-]\d{2}',
                    r'\(\d{3}\)\s*\d{3}[\s\-]?\d{2}[\s\-]?\d{2}',
                ]
                for pattern in phone_patterns:
                    phones = re.findall(pattern, content)
                    for phone in phones:
                        cleaned = re.sub(r'[\s\-\(\)]', '', phone)
                        if len(cleaned) >= 10:
                            found_phones.add(phone.strip())

            except requests.exceptions.RequestException:
                continue

        # Sonuçları derle
        result_parts = []

        if found_emails:
            result_parts.append(f"📧 E-posta adresleri ({len(found_emails)} adet):")
            for email in list(found_emails)[:5]:
                result_parts.append(f"   - {email}")

        if found_phones:
            result_parts.append(f"📞 Telefon numaraları ({len(found_phones)} adet):")
            for phone in list(found_phones)[:5]:
                result_parts.append(f"   - {phone}")

        if not found_emails and not found_phones:
            return (
                f"'{website_url}' web sitesinde e-posta veya telefon numarası bulunamadı. "
                f"Site anti-bot kullanıyor veya bilgiler resim olarak paylaşılmış olabilir."
            )

        return f"🔍 '{website_url}' sitesinden çıkarılan iletişim bilgileri:\n" + "\n".join(result_parts)

    except Exception as e:
        return f"Hata: İletişim bilgileri çıkarılamadı. Detay: {str(e)}"
