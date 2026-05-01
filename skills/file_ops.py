"""
Agency OS V3.0 — Dosya İşlemleri Skill'i
==========================================
Dosya okuma, yazma ve dizin listeleme.
Engineer ajanı tarafından kullanılır.
"""

import os
from crewai.tools import tool


@tool("Write to File")
def write_to_file(file_path: str, content: str) -> str:
    """
    Kodu veya metni belirtilen dosyaya yazar.
    Kullanım: file_path (yol ve dosya adı), content (yazılacak içerik)
    Eğer klasör yoksa oluşturur.
    """
    try:
        directory = os.path.dirname(file_path)
        if directory and not os.path.exists(directory):
            os.makedirs(directory)

        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return f"Başarılı: '{file_path}' dosyasına içerik yazıldı."
    except Exception as e:
        return f"Hata: Dosyaya yazılırken sorun oluştu. Detay: {str(e)}"


@tool("Read from File")
def read_from_file(file_path: str) -> str:
    """
    Belirtilen dosyanın içeriğini okur.
    Kullanım: file_path (okunacak dosyanın tam yolu)
    """
    try:
        if not os.path.exists(file_path):
            return f"Hata: '{file_path}' bulunamadı."

        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        return f"İçerik başarıyla okundu:\n\n{content}"
    except Exception as e:
        return f"Hata: Dosya okunurken sorun oluştu. Detay: {str(e)}"


@tool("List Directory Contents")
def list_directory(directory_path: str) -> str:
    """
    Belirtilen klasördeki dosya ve alt klasörlerin listesini döndürür.
    Kullanım: directory_path (listelenecek klasörün tam yolu)
    """
    try:
        if not os.path.exists(directory_path):
            return f"Hata: '{directory_path}' bulunamadı."

        if not os.path.isdir(directory_path):
            return f"Hata: '{directory_path}' bir klasör değil."

        items = os.listdir(directory_path)
        if not items:
            return f"'{directory_path}' klasörü boş."

        items_str = "\n".join(f"- {item}" for item in sorted(items))
        return f"'{directory_path}' içerisindeki dosyalar ve klasörler:\n{items_str}"

    except Exception as e:
        return f"Hata: Klasör listelenirken sorun oluştu. Detay: {str(e)}"
