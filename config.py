"""
Türkçe NLP Çok-Ajanlı Sistem - Yapılandırma Dosyası
"""
import os

# ──────────────────────────────────────────
# Groq API Ayarları
# ──────────────────────────────────────────
GROQ_API_KEY = os.environ.get(
    "GROQ_API_KEY",
    
)
GROQ_MODEL = "llama-3.3-70b-versatile"
GROQ_TEMPERATURE = 0.3
GROQ_MAX_TOKENS = 4096

# ──────────────────────────────────────────
# Wikipedia Ayarları
# ──────────────────────────────────────────
WIKIPEDIA_API_URL = "https://tr.wikipedia.org/w/api.php"
WIKIPEDIA_LANG = "tr"

# ──────────────────────────────────────────
# Dosya Yolları
# ──────────────────────────────────────────
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
KELIMELER_FILE = os.path.join(DATA_DIR, "kelimeler.txt")
YENI_KELIMELER_FILE = os.path.join(DATA_DIR, "yenikelimeler.txt")
CUMLELER_FILE = os.path.join(DATA_DIR, "cumleler.txt")

# ──────────────────────────────────────────
# Agent Ayarları
# ──────────────────────────────────────────
MIN_KELIME_SAYISI = 10
MIN_YENI_KELIME_SAYISI = 10
MIN_CUMLE_SAYISI = 5
