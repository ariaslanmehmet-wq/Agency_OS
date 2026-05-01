"""
Agency OS V3.0 — CRM Testleri
================================
CRM modüllerinin (database, crm_manager, pipeline) doğrulama testleri.

Kullanım:
    python -m tests.test_crm
"""

import os
import sys

# Proje kök dizinini Python path'ine ekle
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from crm.database import init_database, get_connection
from crm.crm_manager import CRMManager
from crm.pipeline import PipelineManager


def test_database_init():
    """Veritabanı tablolarının oluşturulmasını test eder."""
    print("📝 Test 1: Veritabanı başlatma...")
    init_database()

    conn = get_connection()
    cursor = conn.cursor()

    # Tabloların varlığını kontrol et
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row["name"] for row in cursor.fetchall()]
    conn.close()

    expected_tables = ["leads", "contacts", "deals", "interactions", "projects"]
    for table in expected_tables:
        assert table in tables, f"❌ '{table}' tablosu bulunamadı!"
    print(f"   ✅ {len(expected_tables)} tablo doğrulandı: {expected_tables}")


def test_lead_crud():
    """Lead CRUD operasyonlarını test eder."""
    print("\n📝 Test 2: Lead CRUD...")
    crm = CRMManager()

    # Oluştur
    lead_id = crm.add_lead(
        business_name="Pati Veteriner Kliniği",
        sector="veteriner",
        location="bandırma",
        address="Cumhuriyet Mah. Atatürk Cad. No:42",
        website="https://www.pativet.com",
        google_rating=4.5,
        google_reviews=87,
        source="test"
    )
    assert lead_id > 0, "❌ Lead oluşturulamadı!"
    print(f"   ✅ Lead oluşturuldu: #{lead_id}")

    # Oku
    lead = crm.get_lead(lead_id)
    assert lead is not None, "❌ Lead okunamadı!"
    assert lead["business_name"] == "Pati Veteriner Kliniği"
    print(f"   ✅ Lead okundu: {lead['business_name']}")

    # Güncelle
    crm.update_lead(lead_id, notes="Test notu eklendi")
    lead = crm.get_lead(lead_id)
    assert lead["notes"] == "Test notu eklendi"
    print(f"   ✅ Lead güncellendi: notes='{lead['notes']}'")

    # Duplikasyon kontrolü
    dup_id = crm.add_lead("Pati Veteriner Kliniği", location="bandırma")
    assert dup_id == lead_id, "❌ Duplikasyon kontrolü başarısız!"
    print(f"   ✅ Duplikasyon engellendi: mevcut #{dup_id} döndü")

    return lead_id


def test_contact_crud(lead_id: int):
    """Contact CRUD operasyonlarını test eder."""
    print("\n📝 Test 3: Contact CRUD...")
    crm = CRMManager()

    # E-posta ekle
    c1 = crm.add_contact(lead_id, email="info@pativet.com", is_primary=True)
    assert c1 > 0, "❌ Contact oluşturulamadı!"
    print(f"   ✅ Contact eklendi: #{c1} (email)")

    # Telefon ekle
    c2 = crm.add_contact(lead_id, phone="0266 718 1234")
    assert c2 > 0
    print(f"   ✅ Contact eklendi: #{c2} (telefon)")

    # Duplikasyon
    dup = crm.add_contact(lead_id, email="info@pativet.com")
    assert dup == -1, "❌ E-posta duplikasyon kontrolü başarısız!"
    print(f"   ✅ E-posta duplikasyonu engellendi")

    # Primary email
    primary = crm.get_primary_email(lead_id)
    assert primary == "info@pativet.com"
    print(f"   ✅ Primary email: {primary}")


def test_potential_score(lead_id: int):
    """Potansiyel skor hesaplamasını test eder."""
    print("\n📝 Test 4: Potansiyel Skor...")
    crm = CRMManager()

    score = crm.calculate_potential_score(lead_id)
    print(f"   ✅ Potansiyel skor: {score}/100")
    # website(+20) + email(+20) + phone(+10) + rating>=4(+15) + reviews>=50(+20) + veteriner(+15) = 100
    assert score >= 50, f"❌ Skor çok düşük: {score}"
    print(f"   ✅ Skor beklentileri karşılıyor (>= 50)")


def test_deal_pipeline(lead_id: int):
    """Deal pipeline geçişlerini test eder."""
    print("\n📝 Test 5: Deal Pipeline...")
    crm = CRMManager()
    pipeline = PipelineManager()

    # Deal oluştur
    deal_id = crm.create_deal(
        lead_id,
        project_type="Veteriner Randevu Uygulaması",
        deal_value=7500,
        description="Bandırma'daki veteriner kliniği için randevu takip uygulaması"
    )
    assert deal_id > 0
    print(f"   ✅ Deal oluşturuldu: #{deal_id}")

    # Pipeline geçişleri
    result = pipeline.advance_stage(deal_id, "contacted")
    assert result["success"], f"❌ Geçiş başarısız: {result['message']}"
    print(f"   ✅ {result['message']}")

    result = pipeline.advance_stage(deal_id, "responded")
    assert result["success"]
    print(f"   ✅ {result['message']}")

    result = pipeline.advance_stage(deal_id, "meeting")
    assert result["success"]
    print(f"   ✅ {result['message']}")

    # Geçersiz geçiş testi
    result = pipeline.advance_stage(deal_id, "delivered")
    assert not result["success"]
    print(f"   ✅ Geçersiz geçiş engellendi: meeting → delivered")


def test_follow_up(lead_id: int):
    """Follow-up planlamasını test eder."""
    print("\n📝 Test 6: Follow-up Planlama...")
    crm = CRMManager()
    pipeline = PipelineManager()

    deal_id = crm.create_deal(lead_id, project_type="Test Projesi", deal_value=3000)

    # 3 takip planla
    for i in range(3):
        result = pipeline.schedule_follow_up(deal_id)
        assert result["success"]
        print(f"   ✅ {result['message']}")

    deal = crm.get_deal(deal_id)
    assert deal["follow_up_count"] == 3
    print(f"   ✅ Toplam takip: {deal['follow_up_count']}")


def test_interaction_log(lead_id: int):
    """Etkileşim loglamasını test eder."""
    print("\n📝 Test 7: Etkileşim Logları...")
    crm = CRMManager()

    # E-posta logu
    crm.log_interaction(
        lead_id=lead_id,
        interaction_type="email",
        subject="Veteriner Kliniğiniz İçin Mobil Uygulama Teklifi",
        content="Merhaba, size özel bir uygulama demosu hazırladık...",
        agent_name="sales_agent"
    )
    print("   ✅ E-posta etkileşimi loglandı")

    # Not logu
    crm.log_interaction(
        lead_id=lead_id,
        interaction_type="note",
        subject="İlk değerlendirme",
        content="Yüksek potansiyelli lead, web sitesi güncel.",
        direction="outbound",
        agent_name="ceo_agent"
    )
    print("   ✅ Not etkileşimi loglandı")

    interactions = crm.get_interactions(lead_id)
    assert len(interactions) >= 2
    print(f"   ✅ Toplam etkileşim: {len(interactions)}")


def test_analytics():
    """Analitik ve dashboard testleri."""
    print("\n📝 Test 8: Analitik & Dashboard...")
    crm = CRMManager()

    stats = crm.get_stats()
    assert stats["total_leads"] > 0
    print(f"   ✅ İstatistikler alındı:")
    for key, val in stats.items():
        print(f"      {key}: {val}")

    pipeline_summary = crm.get_pipeline_summary()
    print(f"   ✅ Pipeline özeti alındı ({len(pipeline_summary)} aşama)")

    # Dashboard yazdır
    crm.print_dashboard()


def test_bulk_import():
    """Toplu scrape import testleri."""
    print("\n📝 Test 9: Toplu Import...")
    pipeline = PipelineManager()

    # Simüle edilmiş scrape sonuçları
    mock_results = [
        {
            "name": "Can Veteriner Kliniği",
            "address": "Bandırma Merkez, İstiklal Cad. No:15",
            "phone": "0266 715 2020",
            "website": "https://canvet.com.tr",
            "email": "info@canvet.com.tr",
            "rating": 4.8,
            "reviews": 120,
            "type": "Veteriner"
        },
        {
            "name": "Sevimli Patiler Vet",
            "address": "Bandırma, Yeni Mah.",
            "phone": "0266 712 3030",
            "website": "",
            "rating": 4.2,
            "reviews": 35,
            "type": "Veteriner"
        },
        {
            "name": "Dr. Ahmet Yılmaz Veteriner",
            "address": "Bandırma, 17 Eylül Mah.",
            "phone": "0532 123 4567",
            "website": "https://drahmetvet.com",
            "rating": 4.6,
            "reviews": 68,
            "type": "Veteriner"
        }
    ]

    result = pipeline.bulk_import_from_scrape(mock_results, "veteriner", "bandırma")
    print(f"   ✅ {result['message']}")
    assert result["added"] == 3


def run_all_tests():
    """Tüm CRM testlerini çalıştırır."""
    print("\n" + "═" * 55)
    print("  🧪 AGENCY OS V3.0 — CRM TEST SUITE")
    print("═" * 55)

    try:
        test_database_init()
        lead_id = test_lead_crud()
        test_contact_crud(lead_id)
        test_potential_score(lead_id)
        test_deal_pipeline(lead_id)
        test_follow_up(lead_id)
        test_interaction_log(lead_id)
        test_bulk_import()
        test_analytics()

        print("\n" + "═" * 55)
        print("  ✅ TÜM TESTLER BAŞARIYLA TAMAMLANDI! (9/9)")
        print("═" * 55 + "\n")

    except AssertionError as e:
        print(f"\n❌ TEST BAŞARISIZ: {e}")
    except Exception as e:
        print(f"\n💥 BEKLENMEYEN HATA: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    run_all_tests()
