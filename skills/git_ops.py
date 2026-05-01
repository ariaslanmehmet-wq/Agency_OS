"""
Agency OS V3.0 — Git İşlemleri Skill'i
========================================
Git commit ve push işlemleri.
Engineer ajanı tarafından kullanılır.
"""

import subprocess
from crewai.tools import tool


@tool("Git Commit")
def git_commit(commit_message: str) -> str:
    """
    Değişiklikleri Git deposuna kaydeder.
    Kullanım: commit_message (commit mesajı)
    """
    try:
        subprocess.run("git init", shell=True, check=True, capture_output=True)
        subprocess.run("git add .", shell=True, check=True, capture_output=True)
        subprocess.run(f'git commit -m "{commit_message}"', shell=True, check=True, capture_output=True)
        return f"Başarılı: Kodlar '{commit_message}' mesajıyla commit edildi."
    except Exception as e:
        return f"Hata: Git commit başarısız. Detay: {str(e)}"
