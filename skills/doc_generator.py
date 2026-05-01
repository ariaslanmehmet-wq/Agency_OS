from config.llm_router import LLMRouter
from pathlib import Path

class DocGenerator:
    """README ve API dokümantasyonu üretme araçları."""

    @staticmethod
    def generate_readme(project_path: str, context: str = ""):
        """Proje için kapsamlı bir README.md üretir."""
        prompt = f"""
        Aşağıdaki proje detaylarına dayanarak profesyonel bir README.md dosyası oluştur.
        
        PROJE YOLU: {project_path}
        BAĞLAM: {context}
        
        README şunları içermeli:
        - Proje Başlığı ve Açıklama
        - Kurulum Talimatları
        - Kullanım Kılavuzu
        - Katkıda Bulunma
        - Lisans
        """
        
        router = LLMRouter()
        llm = router.get_llm()
        return llm.call(prompt)

    @staticmethod
    def generate_api_docs(code: str):
        """Kod bloklarından API dokümantasyonu üretir."""
        prompt = f"""
        Aşağıdaki kodu analiz et ve sınıflar/fonksiyonlar için teknik dokümantasyon (Markdown formatında) üret.
        
        KOD:
        {code}
        """
        
        router = LLMRouter()
        llm = router.get_llm()
        return llm.call(prompt)
