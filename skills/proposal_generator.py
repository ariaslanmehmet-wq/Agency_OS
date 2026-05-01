import fitz  # PyMuPDF
from datetime import datetime
from config.settings import Settings
from pathlib import Path

class ProposalGenerator:
    """Teklif oluşturma ve PDF üretme araçları."""

    @staticmethod
    def generate_pdf_proposal(lead_name: str, project_title: str, price: float, complexity: str):
        """Profesyonel bir PDF teklifi oluşturur."""
        doc = fitz.open()  # Yeni boş belge
        page = doc.new_page()
        
        # Fontlar ve renkler
        # Standart fontları kullanıyoruz
        font = "helv"
        
        # Başlık
        page.insert_text((50, 50), "PROJE TEKLİFİ", fontsize=24, fontname=font, color=(0.1, 0.3, 0.6))
        
        # Tarih
        date_str = datetime.now().strftime("%d/%m/%Y")
        page.insert_text((50, 80), f"Tarih: {date_str}", fontsize=12, fontname=font)
        
        # Müşteri Bilgileri
        page.insert_text((50, 120), f"Hazırlanan: {lead_name}", fontsize=14, fontname=font, color=(0,0,0))
        page.insert_text((50, 140), f"Proje: {project_title}", fontsize=16, fontname=font, color=(0.2, 0.2, 0.2))
        
        # İçerik
        content = [
            "Sayın " + lead_name + ",",
            "",
            "İşletmeniz için hazırladığımız çözüm önerisi aşağıdadır:",
            "",
            f"• Proje Kapsamı: {project_title}",
            f"• Karmaşıklık Seviyesi: {complexity}",
            f"• Tahmini Süre: 4 Hafta",
            "",
            "Maliyet Özeti:",
            f"Toplam Proje Bedeli: ${price:,.2f}",
            "",
            "Bu teklif 30 gün boyunca geçerlidir.",
            "",
            "Saygılarımızla,",
            "Agency OS v3.0 Team"
        ]
        
        y_pos = 180
        for line in content:
            page.insert_text((50, y_pos), line, fontsize=11, fontname=font)
            y_pos += 20

        # Kaydet
        output_dir = Settings.GENERATED_PROJECTS_DIR / "proposals"
        output_dir.mkdir(parents=True, exist_ok=True)
        filename = f"proposal_{lead_name.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.pdf"
        output_path = output_dir / filename
        
        doc.save(str(output_path))
        doc.close()
        
        return str(output_path)
