"""
Agency OS V3.0 — Merkezi Orkestratör
======================================
Tüm ajanları, mesajlaşmayı ve iş akışlarını yöneten ana motor.
main.py bu modülü kullanarak sistemi başlatır.
"""

from core.message_bus import MessageBus, Message
from core.agent_registry import AgentRegistry
from agents.ceo_agent import CEOAgent
from agents.scout_agent import ScoutAgent
from agents.sales_agent import SalesAgent
from agents.engineer_agent import EngineerAgent
from crm.crm_manager import CRMManager
from crm.pipeline import PipelineManager
from memory.session_memory import SessionMemory


class Orchestrator:
    """
    Merkezi orkestratör — Agency OS'un kalbi.
    
    Kullanım:
        orch = Orchestrator()
        orch.morning_briefing()
        orch.run_scan("veteriner", "bandırma")
        orch.run_outreach(lead_id=1)
        orch.run_project_setup(deal_id=1, template="expo-typescript")
    """

    def __init__(self):
        print("\n🚀 [Orchestrator] Sistem başlatılıyor...")

        # Çekirdek sistemler
        self.bus = MessageBus()
        self.registry = AgentRegistry()
        self.crm = CRMManager()
        self.pipeline = PipelineManager()
        self.session = SessionMemory()

        # Ajanları oluştur
        self._init_agents()

        print("✅ [Orchestrator] Tüm ajanlar hazır!\n")

    def _init_agents(self):
        """Tüm ajanları başlatır ve kaydeder."""
        # CEO — Mesaj otobüsünü alır
        self.ceo = CEOAgent(message_bus=self.bus)
        self.registry.register("ceo", self.ceo, {
            "description": "Orkestratör ve karar verici",
            "skills": ["web_search", "delegation"],
        })

        # Scout
        self.scout = ScoutAgent()
        self.registry.register("scout", self.scout, {
            "description": "Veri keşfi ve işletme tarama",
            "skills": ["web_search", "web_scraper", "contact_extractor"],
        })
        self.bus.register_agent("scout")

        # Sales
        self.sales = SalesAgent()
        self.registry.register("sales", self.sales, {
            "description": "Satış ve müşteri iletişimi",
            "skills": ["email_sender", "payment_ops"],
        })
        self.bus.register_agent("sales")

        # Engineer
        self.engineer = EngineerAgent()
        self.registry.register("engineer", self.engineer, {
            "description": "Kod üretimi ve proje kurulumu",
            "skills": ["file_ops", "terminal_ops", "git_ops", "project_template"],
        })
        self.bus.register_agent("engineer")

    # ═══════════════════════════════════════════════
    #   ÜST DÜZEY OPERASYONLAR
    # ═══════════════════════════════════════════════

    def morning_briefing(self) -> dict:
        """Jarvis sabah brifing'i."""
        return self.ceo.morning_briefing()

    def run_scan(self, sector: str, location: str) -> dict:
        """Scout ajanını lead tarama görevine gönderir."""
        self.session.start(f"Lead Tarama: {sector} / {location}")

        # CEO'dan Scout'a görev
        self.ceo.delegate_scan(sector, location)

        # Scout çalıştır
        result = self.scout.scan_area(sector, location)

        self.session.add_note(f"Scout taraması tamamlandı: {sector}/{location}", agent="scout")
        self.session.wrapup(f"Lead taraması: {sector} - {location}")

        return result

    def run_outreach(self, lead_id: int) -> dict:
        """Sales ajanını müşteriye outreach gönderecek şekilde çalıştırır."""
        lead = self.crm.get_lead(lead_id)
        if not lead:
            return {"success": False, "message": f"Lead #{lead_id} bulunamadı."}

        self.session.start(f"Outreach: {lead['business_name']}")

        # CEO'dan Sales'e görev
        self.ceo.delegate_outreach(lead_id)

        # Sales çalıştır
        result = self.sales.send_outreach(lead_id)

        self.session.add_note(f"Outreach tamamlandı: {lead['business_name']}", agent="sales")
        self.session.wrapup()

        return result

    def run_follow_ups(self) -> list:
        """Bugün takip edilmesi gereken tüm deal'ler için follow-up gönderir."""
        due = self.pipeline.get_due_follow_ups()
        if not due:
            print("✅ Bugün takip edilmesi gereken deal yok.")
            return []

        results = []
        self.session.start(f"Toplu Follow-up ({len(due)} deal)")

        for deal in due:
            print(f"\n📞 Deal #{deal['id']} ({deal['business_name']}) takip ediliyor...")
            result = self.sales.follow_up(deal["id"])
            results.append(result)
            self.session.add_note(
                f"Follow-up: #{deal['id']} {deal['business_name']} → {result.get('message', '?')}",
                agent="sales"
            )

        self.session.wrapup(f"{len(due)} deal için follow-up tamamlandı")
        return results

    def run_project_setup(self, deal_id: int, template: str = "expo-typescript") -> dict:
        """Engineer ajanını proje kurulumu için çalıştırır."""
        deal = self.crm.get_deal(deal_id)
        if not deal:
            return {"success": False, "message": f"Deal #{deal_id} bulunamadı."}

        lead = self.crm.get_lead(deal["lead_id"])
        project_name = lead["business_name"].replace(" ", "_").lower() + "_app"

        self.session.start(f"Proje Kurulumu: {project_name}")

        # CEO'dan Engineer'a görev
        self.ceo.delegate_project(deal_id, template)

        # Engineer çalıştır
        result = self.engineer.setup_project(template, project_name)

        self.session.add_note(f"Proje kuruldu: {project_name} ({template})", agent="engineer")
        self.session.wrapup()

        return result

    def run_daily_report(self) -> str:
        """CEO'dan günlük rapor oluşturur."""
        return self.ceo.daily_report()

    # ═══════════════════════════════════════════════
    #   TAM OTONOM PIPELINE (Faz 5'te detaylandırılacak)
    # ═══════════════════════════════════════════════

    def run_full_pipeline(self, sector: str, location: str) -> dict:
        """
        Tam otonom pipeline: Tarama → Outreach → Takip
        
        1. Scout: İşletmeleri tarar
        2. CRM: Lead'leri kaydeder, skorlar
        3. Sales: Yüksek skorlulara outreach gönderir
        """
        print("\n" + "═" * 55)
        print("  🚀 TAM OTONOM PIPELINE BAŞLATILDI")
        print(f"  Sektör: {sector} | Lokasyon: {location}")
        print("═" * 55 + "\n")

        self.session.start(f"Tam Pipeline: {sector}/{location}")

        # Adım 1: Tarama
        print("\n▶ ADIM 1/3: Lead Tarama...")
        scan_result = self.scout.scan_area(sector, location)
        self.session.add_note("Adım 1 tamamlandı: Lead taraması", agent="ceo")

        # Adım 2: Yüksek skorlu lead'lere outreach
        print("\n▶ ADIM 2/3: Outreach...")
        leads = self.crm.get_all_leads(sector=sector, location=location, min_score=50)
        outreach_results = []
        for lead in leads[:5]:  # İlk 5 yüksek skorlu
            email = self.crm.get_primary_email(lead["id"])
            if email:
                result = self.sales.send_outreach(lead["id"])
                outreach_results.append(result)
        self.session.add_note(f"Adım 2 tamamlandı: {len(outreach_results)} outreach", agent="ceo")

        # Adım 3: Rapor
        print("\n▶ ADIM 3/3: Günlük Rapor...")
        self.crm.print_dashboard()

        self.session.add_note("Pipeline tamamlandı", agent="ceo")
        self.session.wrapup(f"Tam pipeline: {sector}/{location} — {len(outreach_results)} outreach")

        return {
            "scan": scan_result,
            "outreach_count": len(outreach_results),
            "outreach_results": outreach_results,
        }

    # ═══════════════════════════════════════════════
    #   DURUM VE İSTATİSTİK
    # ═══════════════════════════════════════════════

    def print_system_status(self):
        """Tüm sistemin durumunu yazdırır."""
        from config.settings import Settings
        Settings.print_status()
        self.registry.print_status()
        self.bus.print_status()
        self.crm.print_dashboard()
