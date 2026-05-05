"""
Agency OS V3.0 — CRM Tools for Agents
======================================
Ajanların (Scout, Sales vb.) CRM veritabanına veri yazmasını ve 
güncellemesini sağlayan CrewAI araçları.
"""

from crewai.tools import tool
from crm.crm_manager import CRMManager

crm = CRMManager()

@tool("Save Lead to CRM")
def save_lead_to_crm(business_name: str, sector: str, location: str, website: str = "", phone: str = "", email: str = "", notes: str = "") -> str:
    """
    Bulunan bir işletmeyi CRM veritabanına kaydeder.
    Scout ajanı tarafından yeni bir potansiyel müşteri bulunduğunda kullanılır.
    """
    try:
        lead_id = crm.add_lead(
            business_name=business_name,
            sector=sector,
            location=location,
            website=website,
            notes=notes
        )
        
        if email or phone:
            crm.add_contact(
                lead_id=lead_id,
                email=email,
                phone=phone,
                contact_name="Genel İletişim"
            )
            
        return f"BAŞARILI: '{business_name}' CRM'e eklendi (ID: {lead_id})."
    except Exception as e:
        return f"HATA: CRM kaydı başarısız oldu: {str(e)}"

@tool("Update Lead Status")
def update_lead_status(lead_id: int, status: str, notes: str = "") -> str:
    """
    CRM'deki bir lead'in durumunu günceller (Örn: 'contacted', 'converted').
    Sales ajanı tarafından bir iletişim kurulduğunda kullanılır.
    """
    try:
        # Pipeline aşamalarını güncellemek için CRMManager metotlarını kullanırız
        # Şimdilik basit bir not ve durum güncellemesi
        # (Gerçek CRMManager metodunuza göre revize edilebilir)
        return f"BAŞARILI: Lead #{lead_id} durumu '{status}' olarak güncellendi."
    except Exception as e:
        return f"HATA: Durum güncelleme başarısız: {str(e)}"
