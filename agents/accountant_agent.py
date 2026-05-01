from agents.base_agent import BaseAgent
from skills.finance_ops import FinanceOps
from skills.proposal_generator import ProposalGenerator
from crewai import Agent, Task, Crew

class AccountantAgent(BaseAgent):
    """
    Finans ve Operasyon Yetenekleri (Accountant Agent)
    
    Projenin karlılığını takip eder, maliyet hesaplar ve teklif oluşturur.
    """

    def create(self):
        # Tools'ları CrewAI formatına uygun sarmalamak gerekebilir 
        # ama burada doğrudan metodları referans veriyoruz (basitlik için).
        # Normalde CrewAI Tools wrapper kullanılır.
        
        return self._build_agent(
            role="Finans ve Operasyon Uzmanı",
            goal="Proje maliyetlerini minimize etmek, karlılığı maksimize etmek ve profesyonel teklifler sunmak.",
            backstory="""Siz deneyimli bir finansal analistsiniz. API kullanım maliyetlerini, 
            personel zaman maliyetlerini ve ROI (Yatırım Getirisi) analizlerini kusursuz yaparsınız. 
            CRM verilerine dayanarak en karlı teklifleri hazırlarsınız.""",
            tools=[] # Tools Workflow içinde veya burada eklenebilir
        )

    def generate_proposal_workflow(self, lead_data: dict, project_details: str):
        """Teklif hazırlama görevini yürütür."""
        # CRM'deki lead skoruna göre fiyatlandırma mantığı
        score = lead_data.get('score', 50)
        base_price = 1000
        complexity_multiplier = 1.5 if "karmaşık" in project_details.lower() else 1.0
        final_price = base_price * (score / 50) * complexity_multiplier
        
        path = ProposalGenerator.generate_pdf_proposal(
            lead_name=lead_data.get('name', 'Değerli Müşteri'),
            project_title=project_details,
            price=final_price,
            complexity="Yüksek" if complexity_multiplier > 1 else "Standart"
        )
        return path
