"""
Agency OS V3.0 — Project Delivery Workflow
=============================================
Satış sonrası proje kurulum ve teslimat iş akışı.
Deal dönüştürüldüğünde (converted) otomatik devreye girer.
"""

from crm.crm_manager import CRMManager
from crm.pipeline import PipelineManager
from memory.session_memory import SessionMemory
from memory.rag_engine import RAGEngine


class ProjectDeliveryWorkflow:
    """
    Proje teslimat iş akışı.
    
    Kullanım:
        wf = ProjectDeliveryWorkflow()
        result = wf.setup_and_deliver(deal_id=1, template="expo-typescript")
    """

    TEMPLATES = {
        "expo-typescript": "Expo + TypeScript mobil uygulama",
        "expo-blank": "Expo blank mobil uygulama",
        "nextjs": "Next.js web uygulaması",
        "react": "React SPA web uygulaması",
        "flutter": "Flutter cross-platform uygulama",
    }

    def __init__(self):
        self.crm = CRMManager()
        self.pipeline = PipelineManager()
        self.session = SessionMemory()
        self.rag = RAGEngine()

    def setup_and_deliver(
        self,
        deal_id: int,
        template: str = "expo-typescript",
        features: list = None
    ) -> dict:
        """
        Proje kurar ve teslime hazırlar.
        
        Adımlar:
        1. Deal bilgilerini al
        2. Proje şablonunu kur
        3. Özellikleri ekle (varsa)
        4. Git commit & push
        5. Pipeline'ı "delivered" olarak güncelle
        """
        deal = self.crm.get_deal(deal_id)
        if not deal:
            return {"success": False, "message": f"Deal #{deal_id} bulunamadı."}

        if deal["stage"] not in ["converted", "negotiation", "proposal"]:
            return {
                "success": False,
                "message": f"Deal #{deal_id} henüz proje aşamasında değil (şuan: {deal['stage']})"
            }

        lead = self.crm.get_lead(deal["lead_id"])
        project_name = lead["business_name"].replace(" ", "_").lower() + "_app"

        self.session.start(f"Proje Teslimat: {project_name}")
        self.session.add_note(f"Deal #{deal_id}: {lead['business_name']}", agent="engineer")
        self.session.add_note(f"Şablon: {template} ({self.TEMPLATES.get(template, '?')})", agent="engineer")

        print(f"\n⚙️  Proje Kurulumu: {project_name}")
        print(f"   Şablon: {template}")
        print(f"   Deal: #{deal_id} ({deal['project_type']})")

        # Engineer ajanını çalıştır
        from agents.engineer_agent import EngineerAgent
        engineer = EngineerAgent()

        # Proje kur
        setup_result = engineer.setup_project(template, project_name)
        self.session.add_note(f"Proje kuruldu: {project_name}", agent="engineer")

        # Ek özellikler
        if features:
            for feature in features:
                print(f"   ➕ Özellik ekleniyor: {feature}")
                engineer.write_feature(f"projects/{project_name}", feature)
                self.session.add_note(f"Özellik eklendi: {feature}", agent="engineer")

        # CRM etkileşim logu
        self.crm.log_interaction(
            lead_id=deal["lead_id"],
            deal_id=deal_id,
            interaction_type="delivery",
            subject=f"Proje teslimi: {project_name}",
            content=f"Şablon: {template}, Özellikler: {features or 'temel'}",
            agent_name="engineer_agent"
        )

        # Pipeline güncelle → delivered
        if deal["stage"] == "converted":
            self.pipeline.advance_stage(deal_id, "delivered")

        self.session.wrapup(f"Proje teslimi: {project_name}")

        return {
            "success": True,
            "project_name": project_name,
            "template": template,
            "deal_id": deal_id,
            "setup_result": setup_result,
        }

    def list_templates(self) -> dict:
        """Kullanılabilir proje şablonlarını listeler."""
        print("\n📋 Kullanılabilir Proje Şablonları:")
        for key, desc in self.TEMPLATES.items():
            print(f"   • {key:<20} → {desc}")
        print()
        return self.TEMPLATES
