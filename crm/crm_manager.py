"""
Agency OS V3.0 — CRM Manager
==============================
Leads, contacts, deals ve interactions için CRUD operasyonları.
Tüm veritabanı işlemleri bu modül üzerinden yapılır.
"""

import json
from datetime import datetime, timedelta
from typing import Optional
import psycopg2.extras
from crm.database import get_connection, PIPELINE_STAGES


class CRMManager:
    """
    CRM veritabanı yöneticisi.
    
    Kullanım:
        crm = CRMManager()
        lead_id = crm.add_lead("Pati Veteriner", sector="veteriner", location="bandırma")
        crm.add_contact(lead_id, email="info@pativet.com", phone="0266 718 1234")
        crm.create_deal(lead_id, project_type="Mobil Uygulama", deal_value=5000)
    """

    # ═══════════════════════════════════════════════
    #   LEAD İŞLEMLERİ
    # ═══════════════════════════════════════════════

    def add_lead(
        self,
        business_name: str,
        sector: str = "diğer",
        location: str = "",
        address: str = "",
        website: str = "",
        google_rating: float = 0,
        google_reviews: int = 0,
        business_type: str = "",
        potential_score: int = 0,
        source: str = "scout_agent",
        notes: str = ""
    ) -> int:
        """Yeni lead ekler. Aynı isimde lead varsa mevcut ID'yi döndürür."""
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

        # Duplikasyon kontrolü
        cursor.execute(
            "SELECT id FROM leads WHERE business_name = %s AND location = %s",
            (business_name, location)
        )
        existing = cursor.fetchone()
        if existing:
            conn.close()
            return existing["id"]

        cursor.execute("""
            INSERT INTO leads (business_name, sector, location, address, website,
                             google_rating, google_reviews, business_type,
                             potential_score, source, notes)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (business_name, sector, location, address, website,
              google_rating, google_reviews, business_type,
              potential_score, source, notes))

        lead_id = cursor.lastrowid
        conn.commit()
        conn.close()
        print(f"✅ [CRM] Yeni lead eklendi: #{lead_id} {business_name}")
        return lead_id

    def get_lead(self, lead_id: int) -> Optional[dict]:
        """ID ile lead getirir."""
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cursor.execute("SELECT * FROM leads WHERE id = %s", (lead_id,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None

    def get_all_leads(
        self,
        sector: str = None,
        location: str = None,
        min_score: int = None,
        limit: int = 100
    ) -> list:
        """Lead'leri filtreli listeler."""
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

        query = "SELECT * FROM leads WHERE 1=1"
        params = []

        if sector:
            query += " AND sector = %s"
            params.append(sector)
        if location:
            query += " AND location LIKE %s"
            params.append(f"%{location}%")
        if min_score is not None:
            query += " AND potential_score >= %s"
            params.append(min_score)

        query += " ORDER BY potential_score DESC, created_at DESC LIMIT %s"
        params.append(limit)

        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def update_lead(self, lead_id: int, **kwargs) -> bool:
        """Lead bilgilerini günceller."""
        if not kwargs:
            return False

        conn = get_connection()
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

        kwargs["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        set_clause = ", ".join(f"{k} = %s" for k in kwargs.keys())
        values = list(kwargs.values()) + [lead_id]

        cursor.execute(f"UPDATE leads SET {set_clause} WHERE id = %s", values)
        conn.commit()
        updated = cursor.rowcount > 0
        conn.close()
        return updated

    def delete_lead(self, lead_id: int) -> bool:
        """Lead ve ilişkili tüm verileri siler (CASCADE)."""
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cursor.execute("DELETE FROM leads WHERE id = %s", (lead_id,))
        conn.commit()
        deleted = cursor.rowcount > 0
        conn.close()
        return deleted

    def calculate_potential_score(self, lead_id: int) -> int:
        """
        Lead'in potansiyel skorunu hesaplar (0-100).
        
        Skor kriterleri:
        - Website var: +20
        - E-posta var: +20
        - Telefon var: +10
        - Google puanı >= 4: +15
        - Google yorum sayısı >= 10: +10
        - Google yorum sayısı >= 50: +10 (ek)
        - Sektör uyumu: +15
        """
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

        # Lead bilgileri
        cursor.execute("SELECT * FROM leads WHERE id = %s", (lead_id,))
        lead = cursor.fetchone()
        if not lead:
            conn.close()
            return 0

        # Contact bilgileri
        cursor.execute("SELECT * FROM contacts WHERE lead_id = %s", (lead_id,))
        contacts = cursor.fetchall()

        score = 0

        # Website skoru
        if lead["website"] and lead["website"] != "Website yok":
            score += 20

        # İletişim bilgisi skoru
        has_email = any(c["email"] for c in contacts)
        has_phone = any(c["phone"] for c in contacts)
        if has_email:
            score += 20
        if has_phone:
            score += 10

        # Google puanı
        if lead["google_rating"] and lead["google_rating"] >= 4.0:
            score += 15
        elif lead["google_rating"] and lead["google_rating"] >= 3.0:
            score += 5

        # Google yorum sayısı
        reviews = lead["google_reviews"] or 0
        if reviews >= 50:
            score += 20
        elif reviews >= 10:
            score += 10

        # Yüksek potansiyelli sektörler
        high_value_sectors = ["diş_kliniği", "veteriner", "güzellik_salonu", "spor_salonu"]
        if lead["sector"] in high_value_sectors:
            score += 15

        # Skoru güncelle
        cursor.execute(
            "UPDATE leads SET potential_score = %s, updated_at = %s WHERE id = %s",
            (score, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), lead_id)
        )
        conn.commit()
        conn.close()
        return score

    # ═══════════════════════════════════════════════
    #   CONTACT İŞLEMLERİ
    # ═══════════════════════════════════════════════

    def add_contact(
        self,
        lead_id: int,
        email: str = None,
        phone: str = None,
        contact_name: str = None,
        role: str = None,
        is_primary: bool = False,
        source: str = "web_scrape"
    ) -> int:
        """Lead'e iletişim bilgisi ekler. Duplikasyon kontrolü yapar."""
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

        # E-posta duplikasyon kontrolü
        if email:
            cursor.execute(
                "SELECT id FROM contacts WHERE lead_id = %s AND email = %s",
                (lead_id, email)
            )
            if cursor.fetchone():
                conn.close()
                return -1  # Zaten var

        cursor.execute("""
            INSERT INTO contacts (lead_id, email, phone, contact_name, role,
                                is_primary, source)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (lead_id, email, phone, contact_name, role, int(is_primary), source))

        contact_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return contact_id

    def get_contacts(self, lead_id: int) -> list:
        """Lead'in tüm iletişim bilgilerini getirir."""
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cursor.execute(
            "SELECT * FROM contacts WHERE lead_id = %s ORDER BY is_primary DESC",
            (lead_id,)
        )
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def get_primary_email(self, lead_id: int) -> Optional[str]:
        """Lead'in birincil e-posta adresini döndürür."""
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cursor.execute(
            "SELECT email FROM contacts WHERE lead_id = %s AND email IS NOT NULL "
            "ORDER BY is_primary DESC LIMIT 1",
            (lead_id,)
        )
        row = cursor.fetchone()
        conn.close()
        return row["email"] if row else None

    # ═══════════════════════════════════════════════
    #   DEAL İŞLEMLERİ
    # ═══════════════════════════════════════════════

    def create_deal(
        self,
        lead_id: int,
        project_type: str = "Mobil Uygulama",
        deal_value: float = 5000,
        description: str = "",
        assigned_agent: str = "ceo"
    ) -> int:
        """Yeni satış süreci (deal) oluşturur."""
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

        cursor.execute("""
            INSERT INTO deals (lead_id, stage, deal_value, project_type,
                             description, assigned_agent)
            VALUES (%s, 'new', %s, %s, %s, %s)
        """, (lead_id, deal_value, project_type, description, assigned_agent))

        deal_id = cursor.lastrowid
        conn.commit()
        conn.close()
        print(f"✅ [CRM] Yeni deal oluşturuldu: #{deal_id} ({project_type}, ₺{deal_value:,.0f})")
        return deal_id

    def get_deal(self, deal_id: int) -> Optional[dict]:
        """ID ile deal getirir."""
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cursor.execute("SELECT * FROM deals WHERE id = %s", (deal_id,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None

    def get_deals_by_stage(self, stage: str) -> list:
        """Belirli aşamadaki deal'leri listeler."""
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cursor.execute(
            "SELECT d.*, l.business_name FROM deals d "
            "JOIN leads l ON d.lead_id = l.id "
            "WHERE d.stage = %s ORDER BY d.updated_at DESC",
            (stage,)
        )
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def get_all_deals(self) -> list:
        """Tüm deal'leri lead bilgileriyle birlikte getirir."""
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cursor.execute("""
            SELECT d.*, l.business_name, l.sector, l.location
            FROM deals d
            JOIN leads l ON d.lead_id = l.id
            ORDER BY d.updated_at DESC
        """)
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def update_deal_stage(self, deal_id: int, new_stage: str) -> bool:
        """Deal'in pipeline aşamasını günceller."""
        if new_stage not in PIPELINE_STAGES:
            print(f"❌ [CRM] Geçersiz aşama: {new_stage}. Geçerli: {PIPELINE_STAGES}")
            return False

        conn = get_connection()
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        updates = {"stage": new_stage, "updated_at": now}
        if new_stage == "converted":
            updates["won_at"] = now

        set_clause = ", ".join(f"{k} = %s" for k in updates.keys())
        values = list(updates.values()) + [deal_id]

        cursor.execute(f"UPDATE deals SET {set_clause} WHERE id = %s", values)
        conn.commit()
        conn.close()
        print(f"📊 [CRM] Deal #{deal_id} → {new_stage}")
        return True

    def increment_follow_up(self, deal_id: int, days_until_next: int = 3) -> bool:
        """Follow-up sayısını artırır ve sonraki takip tarihini ayarlar."""
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        now = datetime.now()
        next_follow = (now + timedelta(days=days_until_next)).strftime("%Y-%m-%d %H:%M:%S")

        cursor.execute("""
            UPDATE deals SET
                follow_up_count = follow_up_count + 1,
                last_follow_up = %s,
                next_follow_up = %s,
                updated_at = %s
            WHERE id = %s
        """, (now.strftime("%Y-%m-%d %H:%M:%S"), next_follow, 
              now.strftime("%Y-%m-%d %H:%M:%S"), deal_id))
        conn.commit()
        conn.close()
        return True

    # ═══════════════════════════════════════════════
    #   INTERACTION (ETKİLEŞİM) İŞLEMLERİ
    # ═══════════════════════════════════════════════

    def log_interaction(
        self,
        lead_id: int,
        interaction_type: str,
        subject: str = "",
        content: str = "",
        direction: str = "outbound",
        status: str = "sent",
        agent_name: str = "system",
        deal_id: int = None,
        metadata: dict = None
    ) -> int:
        """Etkileşim logu kaydeder."""
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

        cursor.execute("""
            INSERT INTO interactions (lead_id, deal_id, type, direction,
                                   subject, content, status, agent_name, metadata)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (lead_id, deal_id, interaction_type, direction,
              subject, content, status, agent_name,
              json.dumps(metadata) if metadata else None))

        interaction_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return interaction_id

    def get_interactions(self, lead_id: int, limit: int = 50) -> list:
        """Lead'in etkileşim geçmişini getirir."""
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cursor.execute(
            "SELECT * FROM interactions WHERE lead_id = %s ORDER BY created_at DESC LIMIT %s",
            (lead_id, limit)
        )
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    # ═══════════════════════════════════════════════
    #   ANALİTİK VE RAPORLAMA
    # ═══════════════════════════════════════════════

    def get_pipeline_summary(self) -> dict:
        """Pipeline aşamalarına göre deal sayılarını döndürür."""
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cursor.execute("""
            SELECT stage, COUNT(*) as count, SUM(deal_value) as total_value
            FROM deals GROUP BY stage
        """)
        rows = cursor.fetchall()
        conn.close()

        summary = {stage: {"count": 0, "value": 0} for stage in PIPELINE_STAGES}
        for row in rows:
            summary[row["stage"]] = {
                "count": row["count"],
                "value": row["total_value"] or 0
            }
        return summary

    def get_stats(self) -> dict:
        """Genel CRM istatistikleri."""
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

        stats = {}

        cursor.execute("SELECT COUNT(*) as c FROM leads")
        stats["total_leads"] = cursor.fetchone()["c"]

        cursor.execute("SELECT COUNT(*) as c FROM contacts WHERE email IS NOT NULL")
        stats["total_emails"] = cursor.fetchone()["c"]

        cursor.execute("SELECT COUNT(*) as c FROM deals")
        stats["total_deals"] = cursor.fetchone()["c"]

        cursor.execute("SELECT COUNT(*) as c FROM deals WHERE stage = 'converted'")
        stats["converted_deals"] = cursor.fetchone()["c"]

        cursor.execute("SELECT SUM(deal_value) as s FROM deals WHERE stage = 'converted'")
        row = cursor.fetchone()
        stats["total_revenue"] = row["s"] or 0

        cursor.execute("SELECT COUNT(*) as c FROM interactions")
        stats["total_interactions"] = cursor.fetchone()["c"]

        cursor.execute(
            "SELECT COUNT(*) as c FROM interactions WHERE type = 'email' AND status = 'sent'"
        )
        stats["emails_sent"] = cursor.fetchone()["c"]

        cursor.execute("SELECT AVG(potential_score) as avg FROM leads")
        row = cursor.fetchone()
        stats["avg_potential_score"] = round(row["avg"] or 0, 1)

        conn.close()
        return stats

    def print_dashboard(self):
        """Terminal'de CRM dashboard'u gösterir."""
        stats = self.get_stats()
        pipeline = self.get_pipeline_summary()

        print("\n╔══════════════════════════════════════════════════╗")
        print("║         📋 AGENCY OS — CRM DASHBOARD             ║")
        print("╠══════════════════════════════════════════════════╣")
        print(f"║  📊 Toplam Lead:        {stats['total_leads']:<6}                    ║")
        print(f"║  📧 Toplam E-posta:     {stats['total_emails']:<6}                    ║")
        print(f"║  💼 Toplam Deal:        {stats['total_deals']:<6}                    ║")
        print(f"║  ✅ Dönüştürülen:       {stats['converted_deals']:<6}                    ║")
        print(f"║  💰 Toplam Gelir:       ₺{stats['total_revenue']:>10,.0f}              ║")
        print(f"║  📬 Gönderilen E-posta: {stats['emails_sent']:<6}                    ║")
        print(f"║  ⭐ Ort. Potansiyel:    {stats['avg_potential_score']:<6}                    ║")
        print("╠══════════════════════════════════════════════════╣")
        print("║  📊 PIPELINE DURUMU                               ║")
        print("║  ──────────────────────────────────────────────── ║")

        stage_emojis = {
            "new": "🆕", "contacted": "📞", "responded": "💬",
            "meeting": "🤝", "proposal": "📄", "negotiation": "🔄",
            "converted": "✅", "delivered": "📦", "lost": "❌"
        }

        for stage, data in pipeline.items():
            emoji = stage_emojis.get(stage, "•")
            bar = "█" * min(data["count"], 20)
            print(f"║  {emoji} {stage:<14} {data['count']:>3} deal  ₺{data['value']:>10,.0f} {bar} ║")

        print("╚══════════════════════════════════════════════════╝\n")
