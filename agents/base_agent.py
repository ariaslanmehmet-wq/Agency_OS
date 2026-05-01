"""
Agency OS V3.0 — Temel Ajan Sınıfı
====================================
Tüm uzman ajanların (CEO, Scout, Sales, Engineer) miras alacağı
ortak davranışları ve konfigürasyonu tanımlar.
"""

from crewai import Agent
from config.llm_router import LLMRouter


class BaseAgent:
    """
    Tüm Agency OS ajanları için temel sınıf.
    
    Her ajan:
    - LLM Router üzerinden 3 kademeli fallback'e sahiptir
    - Kendine atanan skill'leri (tools) kullanır
    - Verbose modda çalışır (debug için)
    
    Kullanım:
        class MyAgent(BaseAgent):
            def create(self):
                return self._build_agent(
                    role="Roller",
                    goal="Hedef",
                    backstory="Geçmiş",
                    tools=[tool1, tool2]
                )
    """

    # Singleton router — tüm ajanlar aynı LLM Router'ı paylaşır
    _router = None

    @classmethod
    def _get_router(cls) -> LLMRouter:
        if cls._router is None:
            cls._router = LLMRouter()
        return cls._router

    def _build_agent(
        self,
        role: str,
        goal: str,
        backstory: str,
        tools: list = None,
        allow_delegation: bool = False,
        max_iter: int = 25,
        verbose: bool = True,
    ) -> Agent:
        """
        CrewAI Agent oluşturur.
        
        Args:
            role: Ajanın rolü (Örn: 'Satış Uzmanı')
            goal: Ajanın hedefi
            backstory: Ajanın geçmişi/uzmanlık alanı
            tools: Ajanın kullanabileceği araçlar listesi
            allow_delegation: Alt ajanlara görev devredebilir mi?
            max_iter: Maksimum iterasyon sayısı
            verbose: Detaylı çıktı modu
        """
        router = self._get_router()
        return Agent(
            role=role,
            goal=goal,
            backstory=backstory,
            verbose=verbose,
            allow_delegation=allow_delegation,
            llm=router.get_llm(),
            max_iter=max_iter,
            tools=tools or []
        )
