"""
Agency OS V3.0 — Lead Qualifier Skill
=======================================
İşletme verilerinin kalitesini değerlendirir. İletişim bilgisi
olmayan veya ulaşılamayacak olan 'çöp' işletmeleri otomatik olarak eler.
"""

from crewai.tools import tool

@tool("Qualify Lead")
def qualify_lead(business_info: str) -> str:
    """
    Bir işletmenin verilerini alır ve kaydedilmeye değer olup olmadığını değerlendirir.
    Kullanım: business_info (İşletmenin adı, telefonu, web sitesi gibi bilgilerini içeren metin)
    Dönüş: İşletmenin kalifiye olup olmadığı ('QUALIFIED' veya 'REJECTED') ve nedeni.
    Ajanlar CRM'e kayıt yapmadan önce işletmeleri bu araçtan geçirmelidir.
    """
    
    business_info_lower = business_info.lower()
    
    has_phone = "telefon yok" not in business_info_lower and "telefon:" in business_info_lower
    has_website = "website yok" not in business_info_lower and "website:" in business_info_lower
    has_email = "@" in business_info_lower or "email:" in business_info_lower
    
    # 1. Kural: Hiçbir iletişim bilgisi yoksa ulaşılamaz, tamamen çöp.
    if not has_phone and not has_website and not has_email:
        return "REJECTED: İşletmenin telefonu, e-postası veya web sitesi yok. Ulaşılamaz."

    # 2. Kural: Web sitesi yoksa bu bir web tasarım satış fırsatıdır!
    # Bu yüzden web sitesi olmaması "kötü" bir şey değildir. Ama telefonu olmalı ki arayabilelim.
    if not has_website and not has_phone:
         return "REJECTED: Web sitesi yok ve telefon numarası da yok. Ulaşım imkansız."
         
    # 3. Kural: Google Haritalar üzerinde kalıcı olarak kapalı veya benzeri bir ibare varsa
    if "kalıcı olarak kapalı" in business_info_lower or "permanently closed" in business_info_lower:
        return "REJECTED: İşletme kalıcı olarak kapalı."

    return "QUALIFIED: İşletme gerekli minimum iletişim kriterlerini karşılıyor. CRM'e eklenebilir."
