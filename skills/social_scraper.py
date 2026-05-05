"""
Agency OS V3.0 — Social Scraper Skill
=======================================
İşletmelerin sosyal medya (Instagram, LinkedIn) profillerini arar.
DuckDuckGo kullanarak web araması üzerinden sosyal ağ linklerini bulur.
"""

from crewai.tools import tool
from duckduckgo_search import DDGS

@tool("Search Social Media")
def search_social_media(business_name: str) -> str:
    """
    Bir işletmenin adını kullanarak sosyal medya (Instagram, LinkedIn vb.) hesaplarını bulur.
    Kullanım: business_name (İşletmenin ve lokasyonun adı, örn: 'Ahmet Veteriner Bandırma')
    Dönüş: Bulunan sosyal medya hesaplarının URL'leri ve kısa açıklamaları.
    """
    
    try:
        queries = [
            f"{business_name} site:instagram.com",
            f"{business_name} site:linkedin.com/company"
        ]
        
        results_found = []
        ddgs = DDGS()
        
        for q in queries:
            try:
                # Her platform için en iyi 2 sonucu çek
                search_results = ddgs.text(q, max_results=2)
                for r in search_results:
                    url = r.get('href', '')
                    title = r.get('title', '')
                    if "instagram.com" in url or "linkedin.com/company" in url:
                        results_found.append(f"🔗 {title}\nURL: {url}")
            except Exception as inner_e:
                continue
                
        if results_found:
            return f"Sosyal Medya Profilleri:\n" + "\n".join(results_found)
        else:
            return f"Sosyal Medya araması: '{business_name}' için belirgin bir Instagram veya LinkedIn profili bulunamadı."
            
    except Exception as e:
        return f"Sosyal medya arama hatası: {str(e)}"
