from crewai import Crew, Process, Task
from agents.growth_agent import GrowthAgent
from agents.scout_agent import ScoutAgent

class MarketIntelligenceWorkflow:
    """Pazar araştırması ve büyüme fırsatları iş akışı."""

    def __init__(self):
        self.growth = GrowthAgent().create()
        self.scout = ScoutAgent().create()

    def run(self, sector: str, competitor_urls: list):
        """Rakip analizi ve sosyal dinleme raporu oluşturur."""
        
        # 1. Görev: Rakip Analizi
        competitor_task = Task(
            description=f"Şu rakip sitelerini analiz et: {competitor_urls}. Fiyat ve özellik değişimlerini raporla.",
            agent=self.growth,
            expected_output="Kapsamlı rakip analiz raporu."
        )

        # 2. Görev: Sosyal Dinleme
        social_task = Task(
            description=f"{sector} sektörüyle ilgili X, Reddit ve LinkedIn'deki fırsatları ayıkla.",
            agent=self.growth,
            expected_output="Sıcak lead listesi ve ilk temas önerileri."
        )

        crew = Crew(
            agents=[self.growth],
            tasks=[competitor_task, social_task],
            process=Process.parallel, # Paralel çalışabilirler
            verbose=True
        )

        return crew.kickoff()
