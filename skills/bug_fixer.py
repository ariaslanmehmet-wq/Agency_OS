from config.llm_router import LLMRouter

class BugFixer:
    """Hata analizi ve otomatik düzeltme önerileri (Self-healing)."""

    @staticmethod
    def analyze_test_failure(error_log: str, code: str):
        """Test hatasını analiz eder ve çözüm önerir."""
        prompt = f"""
        Bir test hatası oluştu. Lütfen hatayı analiz et ve koddaki sorunu bulup düzeltilmiş haliyle öner.
        
        HATA LOGU:
        {error_log}
        
        İLGİLİ KOD:
        {code}
        
        Lütfen:
        1. Hatanın kök nedenini açıkla.
        2. Düzeltilmiş kod bloğunu ver.
        """
        
        router = LLMRouter()
        llm = router.get_llm()
        return llm.call(prompt)
