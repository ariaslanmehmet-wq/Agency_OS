"""
Agency OS V3.0 — CEO Agent (Orkestratör — Jarvis)
====================================================
The Commander — Tüm sistemin beyni ve karar vericisi.

Görevleri:
  - Scout, Sales ve Engineer ajanlarına görev atar
  - Pipeline durumunu değerlendirir
  - Strateji kararları alır
  - Günlük rapor oluşturur
  - Kritik kararlar için insan onayı ister
"""

from crewai import Agent, Task, Crew
from agents.base_agent import BaseAgent
from skills.web_search import web_search
from crm.crm_manager import CRMManager
from crm.pipeline import PipelineManager
from memory.rag_engine import RAGEngine
from memory.session_memory import SessionMemory
from core.message_bus import MessageBus, Message


class CEOAgent(BaseAgent):
    """
    CEO Agent (Jarvis) — Tüm ajanları yönetir.
    
    Kullanım:
        ceo = CEOAgent(message_bus)
        ceo.morning_briefing()
        ceo.delegate_scan("veteriner", "bandırma")
        ceo.daily_report()
    """

    def __init__(self, message_bus: MessageBus = None):
        self.crm = CRMManager()
        self.pipeline = PipelineManager()
        self.rag = RAGEngine()
        self.session = SessionMemory()
        self.bus = message_bus or MessageBus()

        self.agent = self._build_agent(
            role="CEO ve Strateji Yöneticisi (Jarvis)",
            goal=(
                "Yapay Zeka Ajansı'nın tüm operasyonlarını yönetmek. "
                "Scout, Sales ve Engineer ajanlarına görev atamak, "
                "pipeline durumunu izlemek, strateji kararları almak "
                "ve günlük operasyonel rapor oluşturmak."
            ),
            backstory=(
                "Sen, bir yazılım ajansının CEO'su ve baş stratejistsinsin. "
                "Scout'un bulduğu lead'leri değerlendirir, Sales'e kimi hedeflemesi "
                "gerektiğini söyler, Engineer'a hangi projeyi kurması gerektiğini iletirsin. "
                "Veri odaklı karar alır, kaynaklarını verimli kullanır ve her zaman "
                "müşteri memnuniyetini ön planda tutarsın. Türkçe çalışırsın."
            ),
            tools=[web_search],
            allow_delegation=True,
            max_iter=15,
        )

        # Message bus'a kaydol
        self.bus.register_agent("ceo")

    def morning_briefing(self) -> dict:
        """
        Sabah brifing'i — Günün durum özeti.
        """
        stats = self.crm.get_stats()
        pipeline = self.crm.get_pipeline_summary()
        due_follow_ups = self.pipeline.get_due_follow_ups()
        stale_deals = self.pipeline.get_stale_deals()

        # Hafızadan son oturum bağlamı
        session_context = self.rag.get_session_context("son durum raporu", top_k=2)

        briefing_parts = [
            "╔══════════════════════════════════════════════════╗",
            "║    🎩 JARVIS — SABAH BRİFİNG'İ                   ║",
            "╠══════════════════════════════════════════════════╣",
            f"║  📊 Lead: {stats['total_leads']}  │  Deal: {stats['total_deals']}  │  "
            f"Dönüşüm: {stats['converted_deals']}           ║",
            f"║  💰 Gelir: ₺{stats['total_revenue']:>10,.0f}  │  "
            f"E-posta: {stats['emails_sent']}                  ║",
            "║  ──────────────────────────────────────────────  ║",
        ]

        if due_follow_ups:
            briefing_parts.append(f"║  🔴 BUGÜN TAKİP: {len(due_follow_ups)} deal                        ║")
            for d in due_follow_ups[:3]:
                briefing_parts.append(
                    f"║    → #{d['id']} {d['business_name'][:20]:<20}              ║"
                )

        if stale_deals:
            briefing_parts.append(f"║  ⚠️  UYKUDA: {len(stale_deals)} deal (7+ gün)                   ║")

        # Öneriler
        briefing_parts.append("║  ──────────────────────────────────────────────  ║")
        briefing_parts.append("║  💡 ÖNERİLER:                                    ║")

        if stats["total_leads"] == 0:
            briefing_parts.append("║    1. Scout'u aktifleştir → Lead taraması yap     ║")
        elif stats["total_deals"] == 0:
            briefing_parts.append("║    1. Yüksek skorlu lead'lere deal oluştur        ║")
        elif due_follow_ups:
            briefing_parts.append(f"║    1. {len(due_follow_ups)} takip e-postası gönder              ║")
        elif stats["converted_deals"] > 0:
            briefing_parts.append("║    1. Dönüşen deal'ler için proje kur             ║")

        briefing_parts.append("╚══════════════════════════════════════════════════╝")

        briefing = "\n".join(briefing_parts)
        print(f"\n{briefing}\n")

        # Oturuma not düş
        self.session.start("Sabah Brifing'i")
        self.session.add_note(f"Lead: {stats['total_leads']}, Deal: {stats['total_deals']}", agent="ceo")
        if due_follow_ups:
            self.session.add_note(f"{len(due_follow_ups)} takip bekliyor", agent="ceo")

        return {
            "stats": stats,
            "due_follow_ups": len(due_follow_ups),
            "stale_deals": len(stale_deals),
            "briefing": briefing
        }

    def delegate_scan(self, sector: str, location: str):
        """Scout ajanına tarama görevi verir."""
        msg = Message(
            sender="ceo",
            receiver="scout",
            msg_type="task",
            content=f"'{location}' bölgesindeki '{sector}' işletmelerini tara.",
            metadata={"sector": sector, "location": location},
            priority=1
        )
        self.bus.send(msg)
        self.session.add_note(f"Scout'a görev: {sector} taraması ({location})", agent="ceo")

    def delegate_outreach(self, lead_id: int):
        """Sales ajanına outreach görevi verir."""
        lead = self.crm.get_lead(lead_id)
        if not lead:
            print(f"❌ Lead #{lead_id} bulunamadı.")
            return

        msg = Message(
            sender="ceo",
            receiver="sales",
            msg_type="task",
            content=f"Lead #{lead_id} ({lead['business_name']}) için satış e-postası gönder.",
            metadata={"lead_id": lead_id},
            priority=2
        )
        self.bus.send(msg)
        self.session.add_note(f"Sales'e görev: #{lead_id} outreach", agent="ceo")

    def delegate_project(self, deal_id: int, template_type: str = "expo-typescript"):
        """Engineer ajanına proje kurulum görevi verir."""
        deal = self.crm.get_deal(deal_id)
        if not deal:
            print(f"❌ Deal #{deal_id} bulunamadı.")
            return

        lead = self.crm.get_lead(deal["lead_id"])
        project_name = lead["business_name"].replace(" ", "_").lower() + "_app"

        msg = Message(
            sender="ceo",
            receiver="engineer",
            msg_type="task",
            content=f"'{project_name}' projesi kur ({template_type}).",
            metadata={"deal_id": deal_id, "template": template_type, "project_name": project_name},
            priority=3
        )
        self.bus.send(msg)
        self.session.add_note(f"Engineer'a görev: {project_name} kur", agent="ceo")

    def daily_report(self) -> str:
        """Günlük operasyonel rapor oluşturur."""
        stats = self.crm.get_stats()
        pipeline = self.crm.get_pipeline_summary()
        bus_stats = self.bus.get_stats()

        task = Task(
            description=(
                f"Aşağıdaki verilere dayanarak günlük operasyonel rapor oluştur:\n\n"
                f"CRM İstatistikleri:\n"
                f"- Toplam Lead: {stats['total_leads']}\n"
                f"- Toplam Deal: {stats['total_deals']}\n"
                f"- Dönüştürülen: {stats['converted_deals']}\n"
                f"- Toplam Gelir: ₺{stats['total_revenue']:,.0f}\n"
                f"- Gönderilen E-posta: {stats['emails_sent']}\n"
                f"- Ortalama Potansiyel: {stats['avg_potential_score']}\n\n"
                f"Mesajlaşma: {bus_stats['total_messages']} mesaj gönderildi\n\n"
                f"Raporu Türkçe olarak, kısa ve öz bir şekilde yaz. "
                f"Önemli metrikleri vurgula ve yarın için öneriler sun."
            ),
            expected_output="Türkçe günlük operasyonel rapor. Kısa, özlü, aksiyon odaklı.",
            agent=self.agent
        )

        crew = Crew(agents=[self.agent], tasks=[task], verbose=True)
        result = crew.kickoff()

        # Strateji loguna kaydet
        self.rag.store.add_memory(
            "strategy_log",
            str(result),
            {"type": "daily_report", "agent": "ceo"}
        )

        return str(result)

    def get_agent(self) -> Agent:
        """CrewAI Agent instance'ını döndürür."""
        return self.agent
