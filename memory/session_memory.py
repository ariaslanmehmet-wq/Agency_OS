"""
Agency OS V3.0 — Oturum Hafıza Yöneticisi (Session Memory)
=============================================================
/wrapup komutu ile oturum sonlarında:
  - Oturumun özetini oluşturur
  - Gelinen aşamayı kaydeder
  - Müşteriye dair notları saklar
  - ChromaDB'ye kalıcı hafıza olarak yazar

Bir sonraki oturumda sistem milyonlarca token yakmak yerine
sadece bu özetleri çeker — NotebookLM "AI Brain" etkisi.
"""

import json
from datetime import datetime
from memory.vector_store import VectorStore
from crm.crm_manager import CRMManager


class SessionMemory:
    """
    Oturum hafıza yöneticisi.
    
    Kullanım:
        session = SessionMemory()
        session.start("Bandırma veteriner taraması")
        session.add_note("3 lead bulundu, 1'ine mail atıldı")
        session.add_note("Pati Vet yüksek potansiyelli")
        summary = session.wrapup()
    """

    def __init__(self):
        self.store = VectorStore()
        self.crm = CRMManager()
        self._current_session = None
        self._notes = []
        self._started_at = None

    def start(self, session_title: str = "Genel Oturum", context: dict = None):
        """
        Yeni oturum başlatır.
        
        Args:
            session_title: Oturum başlığı (örn: "Lead tarama - veteriner")
            context: Ek bağlam (sector, location, deal_id vb.)
        """
        self._current_session = session_title
        self._notes = []
        self._started_at = datetime.now()

        # Geçmiş oturum bağlamını çek
        past_context = self.get_last_sessions(limit=3)
        if past_context:
            print(f"\n💾 [Session] Son {len(past_context)} oturumun özeti yüklendi:")
            for pc in past_context:
                title = pc["metadata"].get("title", "?")
                date = pc["metadata"].get("date", "?")
                print(f"   📝 [{date}] {title}")
            print()

        print(f"🟢 [Session] Oturum başlatıldı: '{session_title}'")
        if context:
            self._notes.append(f"Oturum bağlamı: {json.dumps(context, ensure_ascii=False)}")

    def add_note(self, note: str, agent: str = "user"):
        """Oturuma not ekler."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self._notes.append(f"[{timestamp}] ({agent}) {note}")

    def add_lead_note(self, lead_id: int, note: str):
        """Lead'e özel not ekler ve CRM'e de kaydeder."""
        lead = self.crm.get_lead(lead_id)
        if lead:
            self.add_note(f"Lead #{lead_id} ({lead['business_name']}): {note}", agent="crm")
            # CRM'deki notes alanına da ekle
            existing = lead.get("notes", "") or ""
            date_str = datetime.now().strftime("%Y-%m-%d %H:%M")
            updated_notes = f"{existing}\n[{date_str}] {note}".strip()
            self.crm.update_lead(lead_id, notes=updated_notes)

    def wrapup(self, custom_summary: str = None) -> dict:
        """
        /wrapup — Oturumu özetler ve hafızaya kaydeder.
        
        Args:
            custom_summary: Kullanıcının eklediği özel özet (opsiyonel)
            
        Returns:
            dict: {session_id, title, summary, notes_count, saved_to_memory}
        """
        if not self._current_session:
            print("⚠️ [Session] Aktif oturum yok. Önce session.start() çağırın.")
            return {"success": False, "message": "Aktif oturum yok."}

        ended_at = datetime.now()
        duration = ended_at - self._started_at
        duration_min = int(duration.total_seconds() / 60)

        # Otomatik özet oluştur
        summary_parts = [
            f"## 📝 Oturum Özeti: {self._current_session}",
            f"**Tarih:** {self._started_at.strftime('%Y-%m-%d %H:%M')} → {ended_at.strftime('%H:%M')} ({duration_min} dk)",
            f"**Toplam Not:** {len(self._notes)}",
            "",
        ]

        if custom_summary:
            summary_parts.append(f"### Kullanıcı Özeti\n{custom_summary}\n")

        if self._notes:
            summary_parts.append("### Detaylı Notlar")
            for note in self._notes:
                summary_parts.append(f"- {note}")

        # CRM durumunu ekle
        stats = self.crm.get_stats()
        summary_parts.extend([
            "",
            "### CRM Durumu (Oturum Sonu)",
            f"- Toplam Lead: {stats['total_leads']}",
            f"- Toplam Deal: {stats['total_deals']}",
            f"- Dönüştürülen: {stats['converted_deals']}",
            f"- Gönderilen E-posta: {stats['emails_sent']}",
        ])

        full_summary = "\n".join(summary_parts)

        # ChromaDB'ye kaydet
        session_id = self.store.add_memory(
            collection="session_memory",
            text=full_summary,
            metadata={
                "title": self._current_session,
                "date": self._started_at.strftime("%Y-%m-%d"),
                "duration_minutes": duration_min,
                "notes_count": len(self._notes),
                "leads_count": stats["total_leads"],
                "deals_count": stats["total_deals"],
            }
        )

        # Terminal çıktısı
        print(f"\n{'═' * 50}")
        print(f"  🔄 WRAP-UP — Oturum Kaydedildi")
        print(f"{'═' * 50}")
        print(full_summary)
        print(f"\n💾 Hafıza ID: {session_id}")
        print(f"{'═' * 50}\n")

        # Oturumu sıfırla
        result = {
            "success": True,
            "session_id": session_id,
            "title": self._current_session,
            "summary": full_summary,
            "notes_count": len(self._notes),
            "duration_minutes": duration_min,
        }

        self._current_session = None
        self._notes = []
        self._started_at = None

        return result

    def get_last_sessions(self, limit: int = 5) -> list:
        """Son N oturum özetini getirir."""
        return self.store.get_all("session_memory", limit=limit)

    def recall(self, query: str, top_k: int = 3) -> str:
        """
        Geçmiş oturumlardan ilgili bağlamı hatırlar.
        
        Args:
            query: Neyi hatırlamak istiyorsun? (örn: "veteriner kliniği toplantısı")
            
        Returns:
            str: İlgili oturum özetleri
        """
        results = self.store.search(query, collection="session_memory", n_results=top_k)

        if not results:
            return "💭 Bu konuyla ilgili hafızada kayıt bulunamadı."

        parts = ["💾 Hafızadan çekilen ilgili oturum(lar):\n"]
        for r in results:
            title = r["metadata"].get("title", "?")
            date = r["metadata"].get("date", "?")
            parts.append(f"📝 [{date}] {title}")
            # İlk 500 karakter
            parts.append(r["text"][:500])
            parts.append("---")

        return "\n".join(parts)
