"""
Agency OS V3.0 — Web Arama Skill'i
====================================
DuckDuckGo üzerinden web araması yapar.
Scout ve CEO ajanları tarafından kullanılır.
"""

from crewai.tools import tool
from duckduckgo_search import DDGS


@tool("Web Search")
def web_search(query: str) -> str:
    """
    İnternette güncel bilgi, dokümantasyon veya hata çözümü aramak için kullanılır.
    Kullanım: query (aranacak metin veya soru)
    Sonuçlar hem özet metin hem de URL içerir.
    """
    try:
        results = DDGS().text(query, max_results=5)
        formatted_results = []
        for r in list(results):
            title = r.get('title', '')
            body = r.get('body', '')
            url = r.get('href', '')
            formatted_results.append(f"**{title}**\n{body}\nURL: {url}")
        return "\n\n---\n\n".join(formatted_results) if formatted_results else "Sonuç bulunamadı."
    except Exception as e:
        return f"Hata: Arama yapılamadı. Detay: {str(e)}"
