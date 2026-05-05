"""
Agency OS V3.0 — Scout Agent (Keşif Ajanı)
=============================================
The Hunter — Veri ve Keşif Katmanı.

Görevleri:
  - Belirlenen sektör/lokasyondaki işletmeleri tarar
  - Web sitelerini inceler, SEO analizi yapar
  - İletişim bilgilerini çıkarır (e-posta, telefon)
  - Potansiyel skorunu hesaplar
  - Bulguları CRM'e otomatik kaydeder
"""

from crewai import Agent, Task, Crew
from agents.base_agent import BaseAgent
from skills.web_search import web_search
from skills.web_scraper import search_local_business, scrape_website
from skills.contact_extractor import extract_contact_info
from skills.lead_qualifier import qualify_lead
from skills.social_scraper import search_social_media
from skills.crm_tools import save_lead_to_crm
from crm.crm_manager import CRMManager
from memory.rag_engine import RAGEngine


class ScoutAgent(BaseAgent):
    """
    Keşif Ajanı — İşletmeleri bulur ve analiz eder.
    
    Kullanım:
        scout = ScoutAgent()
        results = scout.scan_area("veteriner", "bandırma")
    """

    SKILLS = [
        web_search, 
        search_local_business, 
        scrape_website, 
        extract_contact_info,
        qualify_lead,
        search_social_media,
        save_lead_to_crm
    ]

    def __init__(self):
        self.crm = CRMManager()
        self.rag = RAGEngine()
        self.agent = self._build_agent(
            role="Veri Keşif Uzmanı (The Hunter)",
            goal=(
                "Belirlenen sektör ve lokasyondaki işletmeleri bulmak, "
                "web sitelerini analiz etmek, iletişim bilgilerini çıkarmak "
                "ve potansiyel müşteri skorunu hesaplamak."
            ),
            backstory=(
                "Sen, dijital dünyada iz sürme konusunda uzmanlaşmış bir keşif ajanısın. "
                "Google Maps, web siteleri ve sosyal medya üzerinden işletmeleri bulur, "
                "iletişim bilgilerini tespit eder ve satış ekibine en yüksek potansiyelli "
                "hedefleri sunarssın. Türk iş dünyasını iyi tanırsın ve Türkçe çalışırsın."
            ),
            tools=self.SKILLS,
            allow_delegation=False,
            max_iter=15,
        )

    def scan_area(self, sector: str, location: str) -> dict:
        """
        Belirli sektör/lokasyonda işletme tarar.
        
        Args:
            sector: Hedef sektör (örn: "veteriner")
            location: Hedef lokasyon (örn: "bandırma")
            
        Returns:
            dict: {leads_found, leads_list, crm_imported}
        """
        # RAG'dan sektörel bağlam çek
        context = self.rag.get_context(
            f"{sector} {location} işletme tarama stratejisi",
            collection="knowledge_base",
            top_k=2
        )

        task = Task(
            description=(
                f"'{location}' bölgesindeki '{sector}' işletmelerini ara ve listele.\n\n"
                f"Yapman gerekenler:\n"
                f"1. 'Search Local Business' aracını kullanarak '{location} {sector}' araması yap ve sonuçları al.\n"
                f"2. Bulduğun her bir işletme için 'Qualify Lead' aracını kullanarak işletmenin çöp mü (REJECTED) yoksa nitelikli mi (QUALIFIED) olduğunu kontrol et.\n"
                f"3. EĞER işletme REJECTED (Reddedilmiş) ise, onu atla ve CRM'e kaydetme.\n"
                f"4. EĞER işletme QUALIFIED ise, 'Search Social Media' aracını kullanarak sosyal medya (Instagram/LinkedIn) hesaplarını bul.\n"
                f"5. Sadece nitelikli olan (QUALIFIED) işletmeleri 'Save Lead to CRM' aracıyla veritabanına kaydet. Notlar kısmına bulduğun sosyal medya hesaplarını ekle.\n"
                f"6. İşlem tamamlandığında reddedilenleri ve CRM'e kaydedilenleri özetleyen bir liste sun.\n\n"
                f"Bağlam bilgisi:\n{context[:500] if context else 'Yok'}"
            ),
            expected_output=(
                "Tarama Özeti:\n"
                "- Toplam Bulunan: X\n"
                "- Reddedilen (Çöp): Y\n"
                "- CRM'e Kaydedilen: Z\n\n"
                "Kaydedilenlerin detaylı listesi (Sosyal medya adresleri dahil). Sonuçları Türkçe olarak sun."
            ),
            agent=self.agent
        )

        crew = Crew(
            agents=[self.agent],
            tasks=[task],
            verbose=True
        )

        print(f"\n🔍 [Scout] '{location}' bölgesinde '{sector}' taraması başlatılıyor...")
        result = crew.kickoff()

        return {
            "sector": sector,
            "location": location,
            "raw_output": str(result),
            "agent": "scout"
        }

    def analyze_website(self, url: str) -> dict:
        """Tek bir web sitesini analiz eder."""
        task = Task(
            description=(
                f"'{url}' web sitesini analiz et.\n\n"
                f"1. Web sitesini 'Scrape Website' ile tara\n"
                f"2. İletişim bilgilerini 'Extract Contact Info' ile çıkar\n"
                f"3. Sonuçları özetle: SEO durumu, içerik kalitesi, eksikler"
            ),
            expected_output=(
                "Web sitesi analiz raporu: site durumu, bulunan iletişim bilgileri, "
                "SEO değerlendirmesi ve iyileştirme önerileri."
            ),
            agent=self.agent
        )

        crew = Crew(agents=[self.agent], tasks=[task], verbose=True)
        result = crew.kickoff()
        return {"url": url, "analysis": str(result)}

    def get_agent(self) -> Agent:
        """CrewAI Agent instance'ını döndürür."""
        return self.agent
