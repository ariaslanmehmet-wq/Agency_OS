"""
Agency OS V3.0 — Lead Generation Workflow
============================================
Tam otonom lead tarama iş akışı.
Scout ajanını kullanarak belirlenen sektör/lokasyondaki
işletmeleri tarar ve CRM'e kaydeder.
"""

from crm.crm_manager import CRMManager
from crm.pipeline import PipelineManager
from memory.session_memory import SessionMemory
from memory.rag_engine import RAGEngine


class LeadGenerationWorkflow:
    """
    Lead tarama iş akışı.
    
    Kullanım:
        wf = LeadGenerationWorkflow()
        result = wf.run("veteriner", "bandırma")
    """

    def __init__(self):
        self.crm = CRMManager()
        self.pipeline = PipelineManager()
        self.session = SessionMemory()
        self.rag = RAGEngine()

    def run(self, sector: str, location: str, max_leads: int = 10) -> dict:
        """
        Lead tarama iş akışını çalıştırır.
        
        Adımlar:
        1. Sektörel strateji bağlamını hafızadan çek
        2. Scout ajanını çalıştır
        3. Sonuçları CRM'e kaydet
        4. Potansiyel skorları hesapla
        5. Oturum özetini kaydet
        """
        self.session.start(f"Lead Tarama: {sector}/{location}")

        # Adım 1: RAG bağlamı
        context = self.rag.get_context(
            f"{sector} işletme tarama stratejisi {location}",
            top_k=2
        )
        self.session.add_note(f"RAG bağlamı çekildi ({len(context)} karakter)", agent="system")

        # Adım 2: Scout çalıştır
        from agents.scout_agent import ScoutAgent
        scout = ScoutAgent()
        self.session.add_note(f"Scout başlatıldı: {sector}/{location}", agent="scout")

        scan_result = scout.scan_area(sector, location)
        raw_output = scan_result.get("raw_output", "")
        self.session.add_note(f"Tarama tamamlandı: {len(raw_output)} karakter çıktı", agent="scout")

        # Adım 3: Sonuçları strateji loguna kaydet
        self.rag.store.add_memory(
            "strategy_log",
            f"Lead tarama sonucu ({sector}/{location}):\n{raw_output[:2000]}",
            {"type": "scan_result", "sector": sector, "location": location}
        )

        # Adım 4: CRM istatistikleri güncelle
        stats = self.crm.get_stats()
        self.session.add_note(
            f"CRM durumu: {stats['total_leads']} lead, {stats['total_deals']} deal",
            agent="system"
        )

        # Adım 5: Wrap-up
        result = self.session.wrapup(
            f"Lead tarama tamamlandı: {sector}/{location}"
        )

        return {
            "success": True,
            "sector": sector,
            "location": location,
            "scan_output": raw_output[:500],
            "crm_stats": stats,
            "session_id": result.get("session_id"),
        }
