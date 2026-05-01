from skills.web_scraper import scrape_website
from config.llm_router import LLMRouter

class CompetitorScout:
    """Rakip analizi ve pazar istihbaratı araçları."""

    @staticmethod
    def analyze_competitor(url: str):
        """Rakip sitesini tarar ve 'yeni özellik' veya 'fiyat değişimi' analizi yapar."""
        site_content = scrape_website(url)
        
        prompt = f"""
        Aşağıdaki rakip web sitesi içeriğini analiz et. 
        Özellikle 'yeni özellikler', 'fiyatlandırma', 'kampanyalar' ve 'stratejik değişiklikler' hakkında bilgi çıkar.
        
        SİTE İÇERİĞİ:
        {site_content}
        
        Lütfen şunları raporla:
        1. Mevcut Fiyatlandırma Modeli.
        2. Öne Çıkan Özellikler.
        3. Son Değişiklikler (varsa).
        4. Bizim için Fırsat/Tehdit analizi.
        """
        
        router = LLMRouter()
        llm = router.get_llm()
        return llm.call(prompt)
