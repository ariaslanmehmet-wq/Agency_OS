from agents.base_agent import BaseAgent
from skills.competitor_scout import CompetitorScout
from skills.social_listener import SocialListener

class GrowthAgent(BaseAgent):
    """
    Gelişmiş Scout & İstihbarat (Growth Agent)
    
    Pazar trendlerini takip eder, rakip analizi yapar ve sosyal dinleme ile lead toplar.
    """

    def create(self):
        return self._build_agent(
            role="Büyüme ve Strateji Uzmanı",
            goal="Pazar fırsatlarını belirlemek, rakipleri takip etmek ve yeni satış kanalları oluşturmak.",
            backstory="""Siz bir pazar istihbaratı dehasısınız. İnternetin en derin köşelerinden 
            rakip verilerini çıkarır, sosyal medyadaki en ufak bir sinyali satış fırsatına dönüştürürsünüz. 
            Büyüme odaklı düşünür ve her zaman bir adım öndesiniz.""",
            tools=[]
        )
