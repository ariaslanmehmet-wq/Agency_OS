"""
Agency OS V3.0 — Outreach Sequence Workflow
==============================================
Müşteri adaylarına otomatik e-posta dizisi gönderir.
3-7 Takip Kuralına göre çalışır.
"""

from crm.crm_manager import CRMManager
from crm.pipeline import PipelineManager
from memory.session_memory import SessionMemory


class OutreachSequenceWorkflow:
    """
    Outreach dizisi iş akışı.
    
    Kullanım:
        wf = OutreachSequenceWorkflow()
        result = wf.run_batch(sector="veteriner", location="bandırma", limit=5)
        result = wf.run_single(lead_id=1)
    """

    def __init__(self):
        self.crm = CRMManager()
        self.pipeline = PipelineManager()
        self.session = SessionMemory()

    def run_single(self, lead_id: int) -> dict:
        """Tek bir lead'e outreach gönderir."""
        lead = self.crm.get_lead(lead_id)
        if not lead:
            return {"success": False, "message": f"Lead #{lead_id} bulunamadı."}

        email = self.crm.get_primary_email(lead_id)
        if not email:
            return {"success": False, "message": f"Lead #{lead_id} için e-posta yok."}

        from agents.sales_agent import SalesAgent
        sales = SalesAgent()
        result = sales.send_outreach(lead_id)

        return result

    def run_batch(
        self,
        sector: str = None,
        location: str = None,
        min_score: int = 50,
        limit: int = 5
    ) -> dict:
        """
        Toplu outreach — yüksek skorlu lead'lere sırayla mail gönderir.
        
        Args:
            sector: Filtre: sektör
            location: Filtre: lokasyon
            min_score: Minimum potansiyel skoru
            limit: Maksimum gönderim sayısı
        """
        self.session.start(f"Toplu Outreach: {sector or 'hepsi'}/{location or 'hepsi'}")

        leads = self.crm.get_all_leads(
            sector=sector,
            location=location,
            min_score=min_score,
            limit=limit
        )

        # E-postası olan lead'leri filtrele
        eligible = []
        for lead in leads:
            email = self.crm.get_primary_email(lead["id"])
            if email:
                eligible.append(lead)

        if not eligible:
            self.session.add_note("Uygun lead bulunamadı", agent="sales")
            self.session.wrapup("Outreach: Uygun lead yok")
            return {
                "success": False,
                "message": "E-postası olan yüksek skorlu lead bulunamadı.",
                "sent": 0
            }

        from agents.sales_agent import SalesAgent
        sales = SalesAgent()

        sent = 0
        results = []
        for lead in eligible:
            self.session.add_note(
                f"Outreach: #{lead['id']} {lead['business_name']} (skor: {lead['potential_score']})",
                agent="sales"
            )
            try:
                result = sales.send_outreach(lead["id"])
                results.append(result)
                sent += 1
            except Exception as e:
                self.session.add_note(f"Hata: #{lead['id']} — {str(e)[:80]}", agent="sales")

        self.session.add_note(f"Toplam {sent}/{len(eligible)} outreach gönderildi", agent="sales")
        self.session.wrapup(f"Toplu outreach: {sent} gönderim")

        return {
            "success": True,
            "sent": sent,
            "total_eligible": len(eligible),
            "results": results,
        }

    def run_follow_ups(self) -> dict:
        """Bugün vadesi gelen tüm follow-up'ları gönderir."""
        self.session.start("Otomatik Follow-up")

        due = self.pipeline.get_due_follow_ups()
        if not due:
            self.session.wrapup("Follow-up: Bugün takip yok")
            return {"success": True, "sent": 0, "message": "Bugün takip yok."}

        from agents.sales_agent import SalesAgent
        sales = SalesAgent()

        sent = 0
        for deal in due:
            self.session.add_note(
                f"Follow-up: #{deal['id']} {deal['business_name']} (takip #{deal['follow_up_count'] + 1})",
                agent="sales"
            )
            try:
                sales.follow_up(deal["id"])
                sent += 1
            except Exception as e:
                self.session.add_note(f"Hata: #{deal['id']} — {str(e)[:80]}", agent="sales")

        self.session.wrapup(f"Follow-up: {sent}/{len(due)} tamamlandı")

        return {
            "success": True,
            "sent": sent,
            "total_due": len(due),
        }
