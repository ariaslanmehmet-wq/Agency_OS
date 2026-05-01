from langchain_openai import ChatOpenAI
from config.settings import Settings
import os

class CodeReviewer:
    """Kod inceleme ve güvenlik denetimi araçları."""

    KARPATHY_RULES = """
    1. Think Before Coding: State assumptions, present multiple interpretations, push back, stop when confused.
    2. Simplicity First: Minimum code, no speculative features, no overengineering.
    3. Surgical Changes: Touch only what you must, match existing style, no drive-by refactoring.
    4. Goal-Driven Execution: Define success criteria (test-first), loop until verified.
    """

    @staticmethod
    def review_code(code: str, file_path: str = ""):
        """Kodu Karpathy kurallarına ve OWASP standartlarına göre inceler."""
        prompt = f"""
        Aşağıdaki kodu 'Karpathy Kuralları' ve 'OWASP Güvenlik Standartları' çerçevesinde incele:
        
        KURALLAR:
        {CodeReviewer.KARPATHY_RULES}
        
        DOSYA: {file_path}
        KOD:
        {code}
        
        Lütfen şunları belirt:
        - Kurallara aykırı (bloated, karmaşık) kısımlar.
        - Güvenlik açıkları (hardcoded keys, injection risk).
        - İyileştirme önerileri.
        - Puan (1-10).
        """
        
        # LLM kullanarak inceleme yap (Burada mevcut router'ı kullanmak daha iyi olabilir)
        # Basitlik için doğrudan bir model çağırıyoruz
        from config.llm_router import LLMRouter
        router = LLMRouter()
        llm = router.get_llm()
        
        response = llm.call(prompt)
        return response

    @staticmethod
    def check_security(code: str):
        """Spesifik güvenlik taraması yapar."""
        vulnerabilities = []
        if "api_key" in code.lower() or "secret" in code.lower():
            if "=" in code and ("'" in code or '"' in code):
                vulnerabilities.append("Olası hardcoded API anahtarı/secret bulundu!")
        
        if "eval(" in code:
            vulnerabilities.append("Tehlikeli eval() kullanımı bulundu!")
            
        return vulnerabilities if vulnerabilities else "Temiz"
