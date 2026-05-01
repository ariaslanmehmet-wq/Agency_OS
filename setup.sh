#!/bin/bash
# ══════════════════════════════════════════════════
# Agency OS V3.0 — Kurulum Scripti
# ══════════════════════════════════════════════════
# Bu scripti çalıştırarak projeyi ayağa kaldırın:
#   chmod +x setup.sh && ./setup.sh
# ══════════════════════════════════════════════════

set -e

echo ""
echo "╔══════════════════════════════════════════════╗"
echo "║  🚀 Agency OS V3.0 — Kurulum Başlıyor...    ║"
echo "╚══════════════════════════════════════════════╝"
echo ""

# Python 3.12 ara (CrewAI 3.10+ gerektirir)
PYTHON_BIN=""
if command -v python3.12 &> /dev/null; then
    PYTHON_BIN="python3.12"
elif [ -x "/opt/homebrew/opt/python@3.12/bin/python3.12" ]; then
    PYTHON_BIN="/opt/homebrew/opt/python@3.12/bin/python3.12"
elif command -v python3.11 &> /dev/null; then
    PYTHON_BIN="python3.11"
elif command -v python3.10 &> /dev/null; then
    PYTHON_BIN="python3.10"
else
    echo "❌ Python 3.10+ bulunamadı!"
    echo "   Kurulum: brew install python@3.12"
    exit 1
fi

echo "🐍 Python: $($PYTHON_BIN --version)"

# 1. Mevcut venv varsa sil
if [ -d "venv" ]; then
    echo "🗑️  Eski sanal ortam siliniyor..."
    rm -rf venv
fi

# 2. Python 3.12 ile yeni sanal ortam oluştur
echo "📦 [1/4] Python sanal ortamı oluşturuluyor..."
$PYTHON_BIN -m venv venv
echo "   ✅ Sanal ortam oluşturuldu."

# 3. Sanal ortamı aktifle
echo "🔌 [2/4] Sanal ortam aktifleştiriliyor..."
source venv/bin/activate
echo "   ✅ Sanal ortam aktif: $(which python) ($(python --version))"

# 4. pip güncelle ve bağımlılıkları kur
echo "📥 [3/4] Bağımlılıklar kuruluyor..."
pip install --upgrade pip
pip install -r requirements.txt
echo "   ✅ Tüm bağımlılıklar kuruldu."

# 5. Data dizinlerini oluştur
echo "📁 [4/4] Veri dizinleri oluşturuluyor..."
mkdir -p data/chroma_db data/logs
echo "   ✅ Veri dizinleri hazır."

echo ""
echo "╔══════════════════════════════════════════════╗"
echo "║  ✅ Kurulum Tamamlandı!                      ║"
echo "║                                              ║"
echo "║  Başlatmak için:                             ║"
echo "║    source venv/bin/activate                  ║"
echo "║    python main.py                            ║"
echo "╚══════════════════════════════════════════════╝"
echo ""
