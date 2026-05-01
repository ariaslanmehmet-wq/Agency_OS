"""
Agency OS V3.0 — Sales Agent (Satış Ajanı)
=============================================
The Closer — Satış ve İletişim Katmanı.

Görevleri:
  - Potansiyel müşterilere kişiselleştirilmiş satış e-postası hazırlar
  - Playbook ve şablonları kullanarak ikna edici metinler yazar
  - Follow-up takibini yönetir
  - Stripe ödeme linkleri oluşturur
  - İletişim loglarını CRM'e kaydeder
"""

from crewai import Agent, Task, Crew
from agents.base_agent import BaseAgent
from skills.email_sender import send_email
from skills.payment_ops import create_payment_link
from skills.web_search import web_search
from crm.crm_manager import CRMManager
from crm.pipeline import PipelineManager
from memory.rag_engine import RAGEngine


class SalesAgent(BaseAgent):
    """
    Satış Ajanı — Müşteriyi ikna eder ve satışı kapatır.
    
    Kullanım:
        sales = SalesAgent()
        result = sales.send_outreach(lead_id=1)
        result = sales.follow_up(deal_id=1)
    """

    SKILLS = [send_email, create_payment_link, web_search]

    def __init__(self):
        self.crm = CRMManager()
        self.pipeline = PipelineManager()
        self.rag = RAGEngine()
        self.agent = self._build_agent(
            role="Satış ve İletişim Uzmanı (The Closer)",
            goal=(
                "Potansiyel müşterilere kişiselleştirilmiş, ikna edici satış "
                "e-postaları göndermek ve satış sürecini yönetmek. Her e-posta "
                "müşterinin sektörüne, lokasyonuna ve ihtiyaçlarına göre özelleştirilmeli."
            ),
            backstory=(
                "Sen, B2B yazılım satışında deneyimli bir satış uzmanısın. "
                "Soğuk erişim, takip e-postaları ve ikna teknikleri konusunda uzmansın. "
                "Müşterilerin ihtiyaçlarını anlayarak değer önerisi sunarsın. "
                "Samimi ama profesyonel bir Türkçe ile yazarsın. "
                "Her zaman 3-7 Takip Kuralını uygularsın."
            ),
            tools=self.SKILLS,
            allow_delegation=False,
            max_iter=10,
        )

    def send_outreach(self, lead_id: int) -> dict:
        """
        Lead'e ilk temas e-postası gönderir.
        
        Args:
            lead_id: CRM'deki lead ID'si
            
        Returns:
            dict: {success, message, deal_id}
        """
        lead = self.crm.get_lead(lead_id)
        if not lead:
            return {"success": False, "message": f"Lead #{lead_id} bulunamadı."}

        email = self.crm.get_primary_email(lead_id)
        if not email:
            return {"success": False, "message": f"Lead #{lead_id} için e-posta bulunamadı."}

        # RAG'dan sektörel satış stratejisi ve şablon çek
        context = self.rag.build_augmented_prompt(
            user_query=(
                f"{lead['sector']} sektöründe {lead['location']} bölgesindeki "
                f"'{lead['business_name']}' işletmesi için kişiselleştirilmiş "
                f"satış e-postası yaz."
            ),
            system_instruction="E-posta şablonlarını ve satış playbook'larını kullan.",
            include_knowledge=True,
            include_sessions=True,
            top_k=3
        )

        task = Task(
            description=(
                f"Aşağıdaki işletmeye kişiselleştirilmiş bir satış e-postası hazırla ve gönder.\n\n"
                f"İşletme Bilgileri:\n"
                f"- Ad: {lead['business_name']}\n"
                f"- Sektör: {lead['sector']}\n"
                f"- Lokasyon: {lead['location']}\n"
                f"- Website: {lead.get('website', 'Yok')}\n"
                f"- Google Puanı: {lead.get('google_rating', 'Yok')}\n"
                f"- E-posta: {email}\n\n"
                f"Bağlam ve Şablonlar:\n{context[:1500]}\n\n"
                f"Kurallar:\n"
                f"1. Konu satırı kısa ve merak uyandırıcı olsun (max 7 kelime)\n"
                f"2. İlk cümle kişiselleştirilmiş olsun (işletme adı + lokasyon)\n"
                f"3. Değer önerisi net ve kısa olsun\n"
                f"4. CTA: '15 dakikalık demo görelim mi?'\n"
                f"5. 'Send Email' aracını kullanarak e-postayı gönder\n"
                f"   to_email: {email}\n"
            ),
            expected_output=(
                "E-posta başarıyla gönderildi mesajı. "
                "Gönderilen e-postanın konu satırı ve ilk birkaç cümlesi."
            ),
            agent=self.agent
        )

        crew = Crew(agents=[self.agent], tasks=[task], verbose=True)

        print(f"\n📞 [Sales] Lead #{lead_id} ({lead['business_name']}) için outreach başlatılıyor...")
        result = crew.kickoff()

        # CRM'e etkileşim logu ekle
        self.crm.log_interaction(
            lead_id=lead_id,
            interaction_type="email",
            subject=f"İlk temas — {lead['business_name']}",
            content=str(result)[:500],
            agent_name="sales_agent",
            status="sent"
        )

        # Pipeline: new → contacted
        deals = self.crm.get_all_deals()
        lead_deals = [d for d in deals if d["lead_id"] == lead_id and d["stage"] == "new"]
        deal_id = None
        if lead_deals:
            deal_id = lead_deals[0]["id"]
            self.pipeline.advance_stage(deal_id, "contacted")

        return {
            "success": True,
            "message": f"✅ {lead['business_name']} için e-posta gönderildi.",
            "lead_id": lead_id,
            "deal_id": deal_id,
            "output": str(result)
        }

    def follow_up(self, deal_id: int) -> dict:
        """
        Deal için takip e-postası gönderir.
        """
        deal = self.crm.get_deal(deal_id)
        if not deal:
            return {"success": False, "message": f"Deal #{deal_id} bulunamadı."}

        lead = self.crm.get_lead(deal["lead_id"])
        email = self.crm.get_primary_email(deal["lead_id"])

        if not email:
            return {"success": False, "message": "E-posta adresi bulunamadı."}

        follow_up_num = deal["follow_up_count"] + 1

        task = Task(
            description=(
                f"Aşağıdaki müşteriye {follow_up_num}. takip e-postasını hazırla ve gönder.\n\n"
                f"İşletme: {lead['business_name']} ({lead['sector']}, {lead['location']})\n"
                f"E-posta: {email}\n"
                f"Önceki takip sayısı: {deal['follow_up_count']}\n\n"
                f"Kurallar:\n"
                f"- Takip #{follow_up_num}: {'Değer hatırlatma' if follow_up_num <= 2 else 'Sosyal kanıt / Referans' if follow_up_num <= 4 else 'Son şans teklifi'}\n"
                f"- Önceki e-postalara atıfta bulun\n"
                f"- Yeni bir açı veya değer öner\n"
                f"- 'Send Email' aracını kullan. to_email: {email}\n"
            ),
            expected_output="Takip e-postası gönderildi mesajı.",
            agent=self.agent
        )

        crew = Crew(agents=[self.agent], tasks=[task], verbose=True)
        result = crew.kickoff()

        # CRM güncelle
        self.pipeline.schedule_follow_up(deal_id)
        self.crm.log_interaction(
            lead_id=deal["lead_id"],
            deal_id=deal_id,
            interaction_type="email",
            subject=f"Takip #{follow_up_num} — {lead['business_name']}",
            content=str(result)[:500],
            agent_name="sales_agent"
        )

        return {
            "success": True,
            "message": f"✅ Takip #{follow_up_num} gönderildi: {lead['business_name']}",
            "deal_id": deal_id,
            "follow_up_number": follow_up_num,
        }

    def get_agent(self) -> Agent:
        """CrewAI Agent instance'ını döndürür."""
        return self.agent
