"""
Agency OS V3.0 — Terminal İşlemleri Skill'i
=============================================
Güvenli terminal komutları çalıştırır.
Engineer ajanı tarafından kullanılır.
"""

import subprocess
from crewai.tools import tool


@tool("Execute Terminal Command")
def execute_command(command: str) -> str:
    """
    Terminal veya komut satırında bir komut çalıştırır ve çıktısını döndürür.
    Kullanım: command (çalıştırılacak komut, örn: 'npm run test')
    Dikkat: Sadece güvenli ve projeyle ilgili komutlar çalıştırılmalıdır.
    """
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=120
        )

        output = result.stdout if result.stdout else ""
        error = result.stderr if result.stderr else ""

        if result.returncode == 0:
            return f"Komut başarıyla çalıştı. Çıktı:\n{output}"
        else:
            return f"Hata (Kod: {result.returncode}).\nÇıktı:\n{output}\nHata:\n{error}"
    except subprocess.TimeoutExpired:
        return "Hata: Komut süresi aşıldı (Timeout)."
    except Exception as e:
        return f"Hata: Komut çalıştırılırken hata oluştu. Detay: {str(e)}"
