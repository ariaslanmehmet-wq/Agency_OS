"""
Agency OS V3.0 — Wrap-up Workflow
====================================
Oturum sonunda tüm sistemin durumunu özetler ve hafızaya kaydeder.
NotebookLM "AI Brain" etkisini sağlar.
"""

from crm.crm_manager import CRMManager
from crm.pipeline import PipelineManager
from memory.session_memory import SessionMemory
from memory.rag_engine import RAGEngine
from memory.vector_store import VectorStore


class WrapupWorkflow:
    """
    Wrap-up iş akışı — Oturum sonu özet ve hafıza kaydı.
    
    Kullanım:
        wf = WrapupWorkflow()
        wf.run()  # İnteraktif wrap-up
        wf.auto_wrapup("Bugün 3 lead bulundu ve 2 outreach gönderildi")
    """

    def __init__(self):
        self.crm = CRMManager()
        self.pipeline = PipelineManager()
        self.session = SessionMemory()
        self.rag = RAGEngine()
        self.store = VectorStore()

    def run(self) -> dict:
        """İnteraktif wrap-up."""
        print("\n🔄 Wrap-up — Oturum Özeti")
        print("═" * 45)

        title = input("   Oturum başlığı (boş = Genel): ").strip() or "Genel Oturum"
        self.session.start(title)

        # CRM durumunu otomatik ekle
        stats = self.crm.get_stats()
        self.session.add_note(
            f"CRM: {stats['total_leads']} lead, {stats['total_deals']} deal, "
            f"₺{stats['total_revenue']:,.0f} gelir",
            agent="system"
        )

        # Kullanıcı notları
        print("   Not ekleyin (boş satır = bitir):")
        while True:
            note = input("   📝 > ").strip()
            if not note:
                break
            self.session.add_note(note, agent="user")

        # Özet
        summary = input("   Genel özet (opsiyonel): ").strip() or None
        result = self.session.wrapup(custom_summary=summary)

        # Strateji loguna da kaydet
        self.store.add_memory(
            "strategy_log",
            result.get("summary", ""),
            {"type": "wrapup", "title": title}
        )

        return result

    def auto_wrapup(self, summary: str, title: str = "Otomatik Wrap-up") -> dict:
        """Programatik wrap-up (ajan tarafından çağrılır)."""
        self.session.start(title)

        stats = self.crm.get_stats()
        self.session.add_note(
            f"Lead: {stats['total_leads']}, Deal: {stats['total_deals']}, "
            f"Gelir: ₺{stats['total_revenue']:,.0f}",
            agent="system"
        )

        result = self.session.wrapup(custom_summary=summary)

        self.store.add_memory(
            "strategy_log",
            result.get("summary", ""),
            {"type": "auto_wrapup", "title": title}
        )

        return result

    def generate_daily_summary(self) -> str:
        """Günlük özet oluşturur."""
        stats = self.crm.get_stats()
        pipeline = self.crm.get_pipeline_summary()
        memory_stats = self.store.get_stats()

        summary_parts = [
            "═══════════════════════════════════════════",
            "  📊 GÜNLÜK ÖZET RAPORU",
            "═══════════════════════════════════════════",
            "",
            "📋 CRM:",
            f"  • {stats['total_leads']} lead, {stats['total_emails']} e-posta",
            f"  • {stats['total_deals']} deal, {stats['converted_deals']} dönüşüm",
            f"  • ₺{stats['total_revenue']:,.0f} toplam gelir",
            f"  • {stats['emails_sent']} e-posta gönderildi",
            f"  • Ort. potansiyel: {stats['avg_potential_score']}",
            "",
            "📊 Pipeline:",
        ]

        stage_emojis = {
            "new": "🆕", "contacted": "📞", "responded": "💬",
            "meeting": "🤝", "proposal": "📄", "negotiation": "🔄",
            "converted": "✅", "delivered": "📦", "lost": "❌"
        }
        for stage, data in pipeline.items():
            if data["count"] > 0:
                emoji = stage_emojis.get(stage, "•")
                summary_parts.append(
                    f"  {emoji} {stage}: {data['count']} deal (₺{data['value']:,.0f})"
                )

        summary_parts.extend([
            "",
            "🧬 Hafıza:",
            f"  • {memory_stats['session_memory']} oturum",
            f"  • {memory_stats['knowledge_base']} bilgi belgesi",
            f"  • {memory_stats['strategy_log']} strateji logu",
            f"  • {memory_stats['total']} toplam belge",
            "",
            "═══════════════════════════════════════════",
        ])

        summary = "\n".join(summary_parts)
        print(f"\n{summary}\n")
        return summary
