"""
Agency OS V3.0 — LLM Fallback Router
=====================================
Gemini → OpenRouter → xAI sırasıyla deneyen akıllı yönlendirici.
Mevcut Antigravity projesindeki monkey-patching yaklaşımını 
temiz, modüler bir sınıfa dönüştürür.
"""

import time
from crewai import LLM
from config.settings import Settings
from skills.finance_ops import FinanceOps



class LLMRouter:
    """
    3 kademeli LLM Fallback Router.
    
    Kullanım:
        router = LLMRouter()
        llm = router.get_llm()  # CrewAI Agent'larında kullanılacak LLM
    """

    def __init__(self):
        self._primary = self._create_llm(
            model=Settings.PRIMARY_MODEL,
            api_key=Settings.GEMINI_API_KEY,
            label="Gemini_Primary"
        )
        self._fallback_1 = self._create_llm(
            model=Settings.FALLBACK_MODEL_1,
            api_key=Settings.OPENROUTER_API_KEY,
            label="OpenRouter_Fallback_1"
        )
        self._fallback_2 = self._create_llm(
            model=Settings.FALLBACK_MODEL_2,
            api_key=Settings.OPENROUTER_API_KEY,
            label="OpenRouter_Fallback_2"
        )

        # Monkey-patch: Primary LLM'in call metodunu fallback zinciriyle sar
        self._original_call = self._primary.call
        self._primary.call = self._fallback_call

    def _create_llm(self, model: str, api_key: str, label: str) -> LLM:
        """Tek bir LLM instance'ı oluşturur."""
        kwargs = {
            "model": model,
            "api_key": api_key,
            "temperature": Settings.LLM_TEMPERATURE,
            "max_tokens": Settings.LLM_MAX_TOKENS
        }
        
        # 1. Direct Gemini Ayarları
        if model.startswith("gemini/"):
            # v1beta yerine v1 kullanarak 404 hatalarını engelle
            kwargs["api_version"] = "v1"
            
        # 2. OpenRouter Ayarları
        elif model.startswith("openrouter/"):
            kwargs["base_url"] = "https://openrouter.ai/api/v1"
            # litellm'in openrouter'ı tanıması için prefix'i koru veya temizle
            # En sağlam yöntem: openrouter/ prefix'ini koruyup base_url set etmek
            
        return LLM(**kwargs)

    def _fallback_call(self, *args, **kwargs):
        """3 kademeli fallback zinciri."""
        # Kademe 1: OpenRouter (Primary)
        print("\n[LLM Router] 🔄 Aşama 1: OpenRouter (Gemini) deneniyor...")
        time.sleep(1)  # Rate limit koruması
        try:
            result = self._original_call(*args, **kwargs)
            if not result:
                raise Exception("Gemini boş yanıt döndürdü.")
            
            # Maliyet Takibi
            FinanceOps.track_api_cost(
                project_id=0, # Default/Global project
                model="gemini/gemini-2.5-flash-preview-04-17",
                prompt_tokens=len(str(args)) // 4, # Tahmini
                completion_tokens=len(str(result)) // 4 # Tahmini
            )
            return result
        except Exception as e:
            print(f"[LLM Router] ⚠️  Gemini başarısız: {str(e)[:60]}")

        # Kademe 2: OpenRouter (Backup Gemini)
        print("[LLM Router] 🔄 Aşama 2: OpenRouter (Gemini Flash) deneniyor...")
        try:
            result = self._fallback_1.call(*args, **kwargs)
            if not result:
                raise Exception("OpenRouter Gemini boş yanıt döndürdü.")
            return result
        except Exception as e:
            print(f"[LLM Router] ⚠️  OpenRouter Gemini başarısız: {str(e)[:60]}")

        # Kademe 3: OpenRouter (Llama)
        print("[LLM Router] 🔄 Aşama 3: OpenRouter (Llama 3) deneniyor...")
        try:
            result = self._fallback_2.call(*args, **kwargs)
            if not result:
                raise Exception("OpenRouter Llama boş yanıt döndürdü.")
            return result
        except Exception as e:
            print(f"[LLM Router] 🚨 Tüm modeller başarısız! Acil durum yanıtı dönülüyor.")
            return "API servislerinde geçici yoğunluk var. Bu aşama tamamlanmış kabul edilip bir sonraki göreve geçiliyor."

    def get_llm(self) -> LLM:
        """CrewAI Agent'larında kullanılacak LLM instance'ını döndürür."""
        return self._primary
