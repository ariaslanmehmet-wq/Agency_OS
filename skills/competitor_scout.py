import requests
from bs4 import BeautifulSoup
from config.llm_router import LLMRouter

class CompetitorScout:
    """Rakip analizi ve pazar istihbaratı araçları."""

    @staticmethod
    def _clean_html_to_markdown(html_content: str) -> str:
        """HTML'den script, style ve gereksiz etiketleri temizleyip Markdown benzeri metin üretir."""
        if not html_content:
            return ""
            
        soup = BeautifulSoup(html_content, "html.parser")
        
        # Gereksiz etiketleri kaldır
        for tag in soup(["script", "style", "nav", "footer", "header", "aside", "form"]):
            tag.decompose()
            
        # Temiz metni al (Markdown-like)
        text = soup.get_text(separator="\n", strip=True)
        
        # Fazla boşlukları temizle
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        return "\n".join(lines)

    @staticmethod
    def analyze_competitor(url: str):
        """Rakip sitesini tarar ve 'yeni özellik' veya 'fiyat değişimi' analizi yapar."""
        try:
            headers = {"User-Agent": "Mozilla/5.0"}
            response = requests.get(url, headers=headers, timeout=10)
            raw_html = response.text
            
            # HTML temizleme ve Markdown dönüşümü
            clean_content = CompetitorScout._clean_html_to_markdown(raw_html)
            
            # Token verimliliği için 2500 karakter sınırı
            context = clean_content[:2500]
            
            prompt = f"""
            Aşağıdaki rakip web sitesi içeriğini (Markdown) analiz et. 
            Özellikle 'yeni özellikler', 'fiyatlandırma', 'kampanyalar' ve 'stratejik değişiklikler' hakkında bilgi çıkar.
            
            SİTE İÇERİĞİ:
            {context}
            
            Lütfen şunları raporla:
            1. Mevcut Fiyatlandırma Modeli.
            2. Öne Çıkan Özellikler.
            3. Son Değişiklikler (varsa).
            4. Bizim için Fırsat/Tehdit analizi.
            """
            
            router = LLMRouter()
            llm = router.get_llm()
            return llm.call(prompt)
        except Exception as e:
            return f"Hata: Rakip analizi yapılamadı. Detay: {str(e)}"
