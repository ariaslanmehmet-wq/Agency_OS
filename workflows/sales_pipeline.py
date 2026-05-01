"""
Agency OS V3.0 — Sales Pipeline Workflow
==========================================
Uçtan uca satış pipeline'ı.
Lead tarama → Outreach → Follow-up → Dönüşüm akışını yönetir.
"""

from crm.crm_manager import CRMManager
from crm.pipeline import PipelineManager
from memory.session_memory import SessionMemory
from workflows.lead_generation import LeadGenerationWorkflow
from workflows.outreach_sequence import OutreachSequenceWorkflow


class SalesPipelineWorkflow:
    """
    Uçtan uca satış pipeline'ı.
    
    Kullanım:
        wf = SalesPipelineWorkflow()
        result = wf.run_full_cycle("veteriner", "bandırma")
        result = wf.run_daily_operations()
    """

    def __init__(self):
        self.crm = CRMManager()
        self.pipeline = PipelineManager()
        self.session = SessionMemory()
        self.lead_wf = LeadGenerationWorkflow()
        self.outreach_wf = OutreachSequenceWorkflow()

    def run_full_cycle(self, sector: str, location: str) -> dict:
        """
        Tam satış döngüsü: Tarama → Outreach → Follow-up
        
        Adımlar:
        1. Lead tarama
        2. Yüksek skorlu lead'lere outreach
        3. Bekleyen follow-up'ları gönder
        4. Rapor oluştur
        """
        self.session.start(f"Tam Satış Döngüsü: {sector}/{location}")

        print("\n" + "═" * 55)
        print("  🚀 TAM SATIŞ DÖNGÜSÜ BAŞLATILDI")
        print(f"  Sektör: {sector} | Lokasyon: {location}")
        print("═" * 55)

        # Adım 1: Lead tarama
        print("\n▶ ADIM 1/4: Lead Tarama...")
        self.session.add_note("Adım 1: Lead tarama başlatıldı", agent="ceo")
        scan_result = self.lead_wf.run(sector, location)

        # Adım 2: Outreach
        print("\n▶ ADIM 2/4: Toplu Outreach...")
        self.session.add_note("Adım 2: Outreach başlatıldı", agent="ceo")
        outreach_result = self.outreach_wf.run_batch(
            sector=sector,
            location=location,
            min_score=50,
            limit=5
        )

        # Adım 3: Follow-up
        print("\n▶ ADIM 3/4: Follow-up...")
        self.session.add_note("Adım 3: Follow-up kontrolü", agent="ceo")
        followup_result = self.outreach_wf.run_follow_ups()

        # Adım 4: Rapor
        print("\n▶ ADIM 4/4: Rapor...")
        stats = self.crm.get_stats()
        self.crm.print_dashboard()
        self.pipeline.print_follow_up_report()

        self.session.add_note(
            f"Döngü tamamlandı: {outreach_result.get('sent', 0)} outreach, "
            f"{followup_result.get('sent', 0)} follow-up",
            agent="ceo"
        )
        self.session.wrapup(f"Tam döngü: {sector}/{location}")

        print("\n" + "═" * 55)
        print("  ✅ TAM SATIŞ DÖNGÜSÜ TAMAMLANDI")
        print("═" * 55 + "\n")

        return {
            "success": True,
            "scan": scan_result,
            "outreach": outreach_result,
            "follow_ups": followup_result,
            "stats": stats,
        }

    def run_daily_operations(self) -> dict:
        """
        Günlük operasyonlar:
        1. Bekleyen follow-up'ları gönder
        2. Uykuda kalan deal'leri raporla
        3. CRM durumunu güncelle
        """
        self.session.start("Günlük Operasyonlar")

        print("\n" + "═" * 55)
        print("  📅 GÜNLÜK OPERASYONLAR")
        print("═" * 55)

        # Follow-up'lar
        print("\n▶ Follow-up Kontrolü...")
        followup_result = self.outreach_wf.run_follow_ups()

        # Uykuda kalan deal'ler
        stale = self.pipeline.get_stale_deals(stale_days=7)
        if stale:
            print(f"\n⚠️  {len(stale)} deal 7+ gündür güncellenmemiş:")
            for d in stale[:5]:
                print(f"   #{d['id']} {d['business_name'][:25]} — {d['stage']}")

        # Rapor
        self.crm.print_dashboard()
        self.pipeline.print_follow_up_report()

        self.session.wrapup("Günlük operasyonlar tamamlandı")

        return {
            "follow_ups": followup_result,
            "stale_deals": len(stale) if stale else 0,
            "stats": self.crm.get_stats(),
        }
