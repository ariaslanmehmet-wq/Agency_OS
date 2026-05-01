"""
Agency OS V3.0 — Workflow Testleri
=====================================
İş akışlarının yapısal doğrulaması.
(LLM çağrıları test edilmez, sadece import ve init kontrolleri.)

Kullanım:
    python -m tests.test_workflows
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_lead_generation_workflow():
    """Lead generation workflow import testi."""
    print("📝 Test 1: Lead Generation Workflow...")
    from workflows.lead_generation import LeadGenerationWorkflow
    wf = LeadGenerationWorkflow()
    assert wf.crm is not None
    assert wf.pipeline is not None
    assert wf.session is not None
    assert wf.rag is not None
    print("   ✅ LeadGenerationWorkflow başarıyla yüklendi")


def test_outreach_sequence_workflow():
    """Outreach sequence workflow import testi."""
    print("\n📝 Test 2: Outreach Sequence Workflow...")
    from workflows.outreach_sequence import OutreachSequenceWorkflow
    wf = OutreachSequenceWorkflow()
    assert wf.crm is not None
    assert wf.pipeline is not None
    assert hasattr(wf, 'run_single')
    assert hasattr(wf, 'run_batch')
    assert hasattr(wf, 'run_follow_ups')
    print("   ✅ OutreachSequenceWorkflow başarıyla yüklendi (3 metod)")


def test_sales_pipeline_workflow():
    """Sales pipeline workflow import testi."""
    print("\n📝 Test 3: Sales Pipeline Workflow...")
    from workflows.sales_pipeline import SalesPipelineWorkflow
    wf = SalesPipelineWorkflow()
    assert wf.crm is not None
    assert wf.lead_wf is not None
    assert wf.outreach_wf is not None
    assert hasattr(wf, 'run_full_cycle')
    assert hasattr(wf, 'run_daily_operations')
    print("   ✅ SalesPipelineWorkflow başarıyla yüklendi (2 ana metod)")


def test_project_delivery_workflow():
    """Project delivery workflow import testi."""
    print("\n📝 Test 4: Project Delivery Workflow...")
    from workflows.project_delivery import ProjectDeliveryWorkflow
    wf = ProjectDeliveryWorkflow()
    assert len(wf.TEMPLATES) == 5
    templates = wf.list_templates()
    assert "expo-typescript" in templates
    assert "nextjs" in templates
    print(f"   ✅ ProjectDeliveryWorkflow başarıyla yüklendi ({len(templates)} şablon)")


def test_wrapup_workflow():
    """Wrapup workflow import testi."""
    print("\n📝 Test 5: Wrapup Workflow...")
    from workflows.wrapup import WrapupWorkflow
    wf = WrapupWorkflow()
    assert wf.crm is not None
    assert wf.store is not None
    assert hasattr(wf, 'run')
    assert hasattr(wf, 'auto_wrapup')
    assert hasattr(wf, 'generate_daily_summary')
    print("   ✅ WrapupWorkflow başarıyla yüklendi (3 metod)")


def test_daily_summary():
    """Günlük özet raporu testi."""
    print("\n📝 Test 6: Günlük Özet Raporu...")
    from workflows.wrapup import WrapupWorkflow
    wf = WrapupWorkflow()
    summary = wf.generate_daily_summary()
    assert "CRM" in summary
    assert "Pipeline" in summary
    assert "Hafıza" in summary
    print("   ✅ Günlük özet raporu oluşturuldu")


def run_all_tests():
    """Tüm workflow testlerini çalıştırır."""
    print("\n" + "═" * 55)
    print("  🧪 AGENCY OS V3.0 — WORKFLOW TEST SUITE")
    print("═" * 55)

    try:
        test_lead_generation_workflow()
        test_outreach_sequence_workflow()
        test_sales_pipeline_workflow()
        test_project_delivery_workflow()
        test_wrapup_workflow()
        test_daily_summary()

        print("\n" + "═" * 55)
        print("  ✅ TÜM WORKFLOW TESTLERİ BAŞARIYLA TAMAMLANDI! (6/6)")
        print("═" * 55 + "\n")

    except AssertionError as e:
        print(f"\n❌ TEST BAŞARISIZ: {e}")
    except Exception as e:
        print(f"\n💥 BEKLENMEYEN HATA: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    run_all_tests()
