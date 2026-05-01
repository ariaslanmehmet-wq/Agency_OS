"""
Agency OS V3.0 — Pipeline Manager
====================================
Lead → Contacted → Meeting → Converted → Delivered pipeline yönetimi.
3-7 Takip Kuralı ve otomatik durum geçişleri.
"""

from datetime import datetime, timedelta
from crm.crm_manager import CRMManager
from crm.database import PIPELINE_STAGES


class PipelineManager:
    """
    Satış pipeline'ını yöneten iş kuralları motoru.
    
    3-7 Takip Kuralı:
    - Gün 1: İlk temas e-postası
    - Gün 3: İlk takip
    - Gün 5: İkinci takip (farklı açı)
    - Gün 7: Son şans teklifi
    - Gün 14: Soğuk erişim (opsiyonel)
    """

    MAX_FOLLOW_UPS = 7  # Maksimum takip sayısı
    FOLLOW_UP_SCHEDULE = [1, 3, 5, 7, 14, 21, 30]  # Gün araları

    def __init__(self):
        self.crm = CRMManager()

    def advance_stage(self, deal_id: int, new_stage: str) -> dict:
        """
        Deal'i bir sonraki aşamaya taşır.
        İş kurallarını kontrol eder ve geçersiz geçişleri engeller.
        """
        deal = self.crm.get_deal(deal_id)
        if not deal:
            return {"success": False, "message": f"Deal #{deal_id} bulunamadı."}

        current_stage = deal["stage"]

        # Geçiş kuralları
        valid_transitions = {
            "new": ["contacted", "lost"],
            "contacted": ["responded", "meeting", "lost"],
            "responded": ["meeting", "proposal", "lost"],
            "meeting": ["proposal", "negotiation", "lost"],
            "proposal": ["negotiation", "converted", "lost"],
            "negotiation": ["converted", "lost"],
            "converted": ["delivered"],
            "delivered": [],  # Son aşama
            "lost": ["new"],  # Tekrar canlandırma
        }

        allowed = valid_transitions.get(current_stage, [])
        if new_stage not in allowed:
            return {
                "success": False,
                "message": f"❌ Geçersiz geçiş: {current_stage} → {new_stage}. "
                           f"İzin verilen: {allowed}"
            }

        # Geçişi uygula
        self.crm.update_deal_stage(deal_id, new_stage)

        # Etkileşim logu
        self.crm.log_interaction(
            lead_id=deal["lead_id"],
            deal_id=deal_id,
            interaction_type="system",
            subject=f"Pipeline geçişi: {current_stage} → {new_stage}",
            content=f"Deal #{deal_id} otomatik olarak {new_stage} aşamasına taşındı.",
            agent_name="pipeline_manager"
        )

        return {
            "success": True,
            "message": f"✅ Deal #{deal_id}: {current_stage} → {new_stage}",
            "deal_id": deal_id,
            "old_stage": current_stage,
            "new_stage": new_stage
        }

    def schedule_follow_up(self, deal_id: int) -> dict:
        """
        3-7 Takip Kuralına göre sonraki follow-up'ı planlar.
        """
        deal = self.crm.get_deal(deal_id)
        if not deal:
            return {"success": False, "message": "Deal bulunamadı."}

        follow_up_count = deal["follow_up_count"]

        if follow_up_count >= self.MAX_FOLLOW_UPS:
            # Maksimum takibe ulaşıldı, kaybedildi olarak işaretle
            self.advance_stage(deal_id, "lost")
            self.crm.update_deal_stage(deal_id, "lost")
            conn = self.crm.get_connection() if hasattr(self.crm, 'get_connection') else None
            return {
                "success": False,
                "message": f"⚠️ Deal #{deal_id}: {self.MAX_FOLLOW_UPS} takipten yanıt alınamadı. "
                           f"Kaybedildi olarak işaretlendi."
            }

        # Sonraki takip zamanını hesapla
        schedule_index = min(follow_up_count, len(self.FOLLOW_UP_SCHEDULE) - 1)
        days_until_next = self.FOLLOW_UP_SCHEDULE[schedule_index]

        self.crm.increment_follow_up(deal_id, days_until_next)

        return {
            "success": True,
            "message": f"📅 Deal #{deal_id}: Takip #{follow_up_count + 1} planlandı "
                       f"({days_until_next} gün sonra)",
            "follow_up_number": follow_up_count + 1,
            "days_until_next": days_until_next
        }

    def get_due_follow_ups(self) -> list:
        """Bugün veya geçmiş tarihte takip edilmesi gereken deal'leri döndürür."""
        from crm.database import get_connection
        conn = get_connection()
        cursor = conn.cursor()

        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute("""
            SELECT d.*, l.business_name, l.sector
            FROM deals d
            JOIN leads l ON d.lead_id = l.id
            WHERE d.next_follow_up IS NOT NULL
              AND d.next_follow_up <= ?
              AND d.stage NOT IN ('converted', 'delivered', 'lost')
            ORDER BY d.next_follow_up ASC
        """, (now,))

        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def get_stale_deals(self, stale_days: int = 7) -> list:
        """Belirli süredir güncellenmemiş aktif deal'leri döndürür."""
        from crm.database import get_connection
        conn = get_connection()
        cursor = conn.cursor()

        cutoff = (datetime.now() - timedelta(days=stale_days)).strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute("""
            SELECT d.*, l.business_name
            FROM deals d
            JOIN leads l ON d.lead_id = l.id
            WHERE d.updated_at < ?
              AND d.stage NOT IN ('converted', 'delivered', 'lost')
            ORDER BY d.updated_at ASC
        """, (cutoff,))

        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def bulk_import_from_scrape(self, scrape_results: list, sector: str, location: str) -> dict:
        """
        Scout ajanın scrape sonuçlarını toplu olarak CRM'e aktarır.
        
        Args:
            scrape_results: [{name, address, phone, website, rating, reviews, type}]
            sector: Sektör kodu
            location: Lokasyon
            
        Returns:
            dict: İstatistikler (eklenen, atlanan, toplam)
        """
        added = 0
        skipped = 0

        for biz in scrape_results:
            lead_id = self.crm.add_lead(
                business_name=biz.get("name", "Bilinmiyor"),
                sector=sector,
                location=location,
                address=biz.get("address", ""),
                website=biz.get("website", ""),
                google_rating=biz.get("rating", 0),
                google_reviews=biz.get("reviews", 0),
                business_type=biz.get("type", ""),
                source="scout_agent"
            )

            # İletişim bilgilerini ekle
            if biz.get("phone"):
                self.crm.add_contact(lead_id, phone=biz["phone"])
            if biz.get("email"):
                self.crm.add_contact(lead_id, email=biz["email"])

            # Potansiyel skoru hesapla
            self.crm.calculate_potential_score(lead_id)

            # Deal oluştur
            self.crm.create_deal(lead_id, project_type="Mobil Uygulama")

            added += 1

        return {
            "added": added,
            "skipped": skipped,
            "total": added + skipped,
            "message": f"✅ {added} lead CRM'e aktarıldı, {skipped} duplike atlandı."
        }

    def print_follow_up_report(self):
        """Takip edilmesi gereken deal'lerin raporunu yazdırır."""
        due = self.get_due_follow_ups()
        stale = self.get_stale_deals()

        print("\n╔══════════════════════════════════════════════════╗")
        print("║      📅 TAKİP RAPORU (Follow-up Report)          ║")
        print("╠══════════════════════════════════════════════════╣")

        if due:
            print(f"║  🔴 BUGÜN TAKİP EDİLMESİ GEREKEN: {len(due)} deal        ║")
            print("║  ────────────────────────────────────────────── ║")
            for d in due:
                print(f"║  #{d['id']} {d['business_name'][:20]:<20} "
                      f"Takip #{d['follow_up_count']} ║")
        else:
            print("║  ✅ Bugün takip edilmesi gereken deal yok.        ║")

        if stale:
            print(f"║                                                  ║")
            print(f"║  ⚠️  UYKUDA KALAN: {len(stale)} deal (7+ gün)            ║")
            print("║  ────────────────────────────────────────────── ║")
            for d in stale[:5]:
                print(f"║  #{d['id']} {d['business_name'][:20]:<20} "
                      f"{d['stage']:<12}  ║")

        print("╚══════════════════════════════════════════════════╝\n")
