from config.llm_router import LLMRouter

class SocialListener:
    """Sosyal dinleme ve satış fırsatı (Lead) yakalama araçları."""

    @staticmethod
    def listen_keywords(keywords: list):
        """Twitter, Reddit ve LinkedIn üzerinde anahtar kelimeleri takip eder (Simüle)."""
        # Gerçek implementasyonda PRAW (Reddit) veya Tweepy (X) kullanılabilir.
        
        simulated_data = [
            {"platform": "Reddit", "user": "tech_guy", "text": f"Looking for a {keywords[0]} service in Istanbul.", "link": "reddit.com/r/turkey/123"},
            {"platform": "X (Twitter)", "user": "startup_ceo", "text": f"We need a reliable {keywords[0]} partner ASAP! #startup", "link": "x.com/status/456"}
        ]
        
        prompt = f"""
        Aşağıdaki sosyal medya verilerini incele ve gerçek satış fırsatı olabilecek 'Lead'leri ayıkla.
        
        ANAHTAR KELİMELER: {keywords}
        VERİLER:
        {simulated_data}
        
        Lütfen şunları çıkar:
        - Kişi/Hesap.
        - İhtiyaç Özeti.
        - Sıcaklık Skoru (1-100).
        - Sales Agent için önerilen ilk mesaj.
        """
        
        router = LLMRouter()
        llm = router.get_llm()
        return llm.call(prompt)
