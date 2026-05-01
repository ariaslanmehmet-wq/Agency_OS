"""
Agency OS V3.0 — CRM Veritabanı Modeli
========================================
SQLite tabanlı CRM veritabanı şeması.
Tüm lead'ler, iletişim bilgileri, anlaşmalar ve etkileşim logları burada saklanır.

Tablolar:
    - leads: İşletme bilgileri ve potansiyel skoru
    - contacts: E-posta, telefon, LinkedIn bilgileri
    - deals: Satış süreçleri (pipeline aşamaları)
    - interactions: Tüm iletişim kayıtları
    - projects: Teslim edilen projeler
"""

import sqlite3
import os
from datetime import datetime
from config.settings import Settings


# ─── Pipeline Aşamaları ───────────────────────────
PIPELINE_STAGES = [
    "new",          # Yeni keşfedildi
    "contacted",    # İlk temas yapıldı
    "responded",    # Müşteri yanıt verdi
    "meeting",      # Toplantı planlandı
    "proposal",     # Teklif gönderildi
    "negotiation",  # Pazarlık aşaması
    "converted",    # Satış tamamlandı ✅
    "delivered",    # Proje teslim edildi ✅
    "lost",         # Kaybedildi ❌
]

# ─── Sektör Listesi ───────────────────────────────
SECTORS = [
    "veteriner", "diş_kliniği", "restoran", "kafe",
    "spor_salonu", "güzellik_salonu", "eczane", "otel",
    "oto_servis", "hukuk_bürosu", "muhasebe", "eğitim",
    "sağlık", "e-ticaret", "inşaat", "diğer"
]


def get_connection() -> sqlite3.Connection:
    """SQLite bağlantısı oluşturur."""
    Settings.ensure_dirs()
    conn = sqlite3.connect(str(Settings.DB_PATH))
    conn.row_factory = sqlite3.Row  # Dict-like erişim
    conn.execute("PRAGMA journal_mode=WAL")  # Performans
    conn.execute("PRAGMA foreign_keys=ON")   # İlişkisel bütünlük
    return conn


def init_database():
    """
    Tüm tabloları oluşturur (eğer yoksa).
    Uygulama başlatıldığında çağrılmalıdır.
    """
    conn = get_connection()
    cursor = conn.cursor()

    # ─── LEADS TABLOSU ─────────────────────────────
    # İşletme bilgileri ve potansiyel skoru
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS leads (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            business_name   TEXT NOT NULL,
            sector          TEXT DEFAULT 'diğer',
            location        TEXT,
            address         TEXT,
            website         TEXT,
            google_rating   REAL,
            google_reviews  INTEGER DEFAULT 0,
            business_type   TEXT,
            potential_score  INTEGER DEFAULT 0,
            source          TEXT DEFAULT 'manual',
            notes           TEXT,
            created_at      TEXT DEFAULT (datetime('now', 'localtime')),
            updated_at      TEXT DEFAULT (datetime('now', 'localtime'))
        )
    """)

    # ─── CONTACTS TABLOSU ──────────────────────────
    # İletişim bilgileri (bir lead'in birden fazla contact'ı olabilir)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS contacts (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            lead_id         INTEGER NOT NULL,
            email           TEXT,
            phone           TEXT,
            contact_name    TEXT,
            role            TEXT,
            linkedin_url    TEXT,
            is_primary      INTEGER DEFAULT 0,
            is_verified     INTEGER DEFAULT 0,
            source          TEXT DEFAULT 'web_scrape',
            created_at      TEXT DEFAULT (datetime('now', 'localtime')),
            FOREIGN KEY (lead_id) REFERENCES leads(id) ON DELETE CASCADE
        )
    """)

    # ─── DEALS TABLOSU ─────────────────────────────
    # Satış süreçleri (pipeline)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS deals (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            lead_id         INTEGER NOT NULL,
            stage           TEXT DEFAULT 'new',
            deal_value      REAL DEFAULT 0,
            currency        TEXT DEFAULT 'TRY',
            project_type    TEXT,
            description     TEXT,
            assigned_agent  TEXT DEFAULT 'ceo',
            stripe_link     TEXT,
            github_repo     TEXT,
            follow_up_count INTEGER DEFAULT 0,
            last_follow_up  TEXT,
            next_follow_up  TEXT,
            won_at          TEXT,
            lost_reason     TEXT,
            created_at      TEXT DEFAULT (datetime('now', 'localtime')),
            updated_at      TEXT DEFAULT (datetime('now', 'localtime')),
            FOREIGN KEY (lead_id) REFERENCES leads(id) ON DELETE CASCADE
        )
    """)

    # ─── INTERACTIONS TABLOSU ──────────────────────
    # Tüm iletişim logları (e-posta, arama, not)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS interactions (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            lead_id         INTEGER NOT NULL,
            deal_id         INTEGER,
            type            TEXT NOT NULL,
            direction       TEXT DEFAULT 'outbound',
            subject         TEXT,
            content         TEXT,
            status          TEXT DEFAULT 'sent',
            agent_name      TEXT,
            metadata        TEXT,
            created_at      TEXT DEFAULT (datetime('now', 'localtime')),
            FOREIGN KEY (lead_id) REFERENCES leads(id) ON DELETE CASCADE,
            FOREIGN KEY (deal_id) REFERENCES deals(id) ON DELETE SET NULL
        )
    """)
    # type: 'email', 'sms', 'call', 'meeting', 'note', 'system'
    # direction: 'inbound', 'outbound'
    # status: 'sent', 'delivered', 'opened', 'replied', 'bounced', 'failed'

    # ─── PROJECTS TABLOSU ──────────────────────────
    # Teslim edilen projeler
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS projects (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            deal_id         INTEGER NOT NULL,
            lead_id         INTEGER NOT NULL,
            project_name    TEXT,
            template_type   TEXT,
            github_url      TEXT,
            status          TEXT DEFAULT 'pending',
            delivered_at    TEXT,
            customer_feedback TEXT,
            created_at      TEXT DEFAULT (datetime('now', 'localtime')),
            FOREIGN KEY (deal_id) REFERENCES deals(id),
            FOREIGN KEY (lead_id) REFERENCES leads(id)
        )
    """)
    # status: 'pending', 'building', 'testing', 'delivered', 'revision'

    # ─── İNDEKSLER ─────────────────────────────────
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_leads_sector ON leads(sector)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_leads_location ON leads(location)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_leads_score ON leads(potential_score DESC)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_contacts_lead ON contacts(lead_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_contacts_email ON contacts(email)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_deals_stage ON deals(stage)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_deals_lead ON deals(lead_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_interactions_lead ON interactions(lead_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_interactions_type ON interactions(type)")

    conn.commit()
    conn.close()
    print("✅ [CRM] Veritabanı başarıyla oluşturuldu/doğrulandı.")


# Modül import edildiğinde veritabanını garanti et
init_database()
