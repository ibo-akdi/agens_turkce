"""
Storage Agent — Veri Kaydetme
Kelimeleri ve analiz sonuçlarını dosyalara kaydeder.
"""
import os
from agents.base_agent import BaseAgent
import config


class StorageAgent(BaseAgent):
    """Verileri dosyaya kaydeden agent."""

    def __init__(self):
        super().__init__(
            name="Storage Agent",
            emoji="[SAV]",
            description="Verileri dosyalara kaydediyor...",
        )

    def execute(self, data: dict) -> dict:
        # data klasörünü oluştur
        os.makedirs(config.DATA_DIR, exist_ok=True)

        # ──────────────────────────────────────
        # 1. Morfoloji sonuçlarını kaydet (kelimeler.txt)
        # ──────────────────────────────────────
        morfoloji = data.get("morfoloji", [])
        if morfoloji:
            self._save_kelimeler(morfoloji)

        # ──────────────────────────────────────
        # 2. Yeni kelimeleri kaydet (yenikelimeler.txt)
        # ──────────────────────────────────────
        yeni_kelimeler = data.get("yeni_kelimeler", [])
        if yeni_kelimeler:
            self._save_yeni_kelimeler(yeni_kelimeler)

        # ──────────────────────────────────────
        # 3. Cümleleri kaydet (cumleler.txt) - varsa
        # ──────────────────────────────────────
        cumleler = data.get("cumleler", [])
        paragraf = data.get("paragraf", "")
        if cumleler or paragraf:
            self._save_cumleler(cumleler, paragraf)

        return data

    def _save_kelimeler(self, morfoloji: list):
        """Morfoloji sonuçlarını kelimeler.txt dosyasına kaydeder."""
        # Mevcut kelimeleri oku (tekrar engelleme)
        existing = set()
        if os.path.exists(config.KELIMELER_FILE):
            with open(config.KELIMELER_FILE, "r", encoding="utf-8") as f:
                for line in f:
                    if "|" in line and not line.startswith("=") and not line.startswith("-"):
                        parts = line.strip().split("|")
                        if len(parts) >= 1:
                            existing.add(parts[0].strip().lower())

        with open(config.KELIMELER_FILE, "a", encoding="utf-8") as f:
            # Eğer dosya yeni açılıyorsa (boşsa) başlık ekle
            if len(existing) == 0:
                f.write("=" * 60 + "\n")
                f.write(" MORFOLOJIK ANALİZ SONUÇLARI\n")
                f.write(" Oluşturulma: Otomatik Pipeline\n")
                f.write("=" * 60 + "\n\n")
                f.write(f"{'Kelime':<20} | {'Kök':<15} | {'Ekler':<20} | {'Yapı':<12} | {'Köken':<12}\n")
                f.write("-" * 85 + "\n")

            count = 0
            for item in morfoloji:
                kelime = item.get("kelime", "?")
                if kelime.lower() in existing:
                    continue
                kok = item.get("kok", "?")
                ekler = item.get("ekler", "-")
                yapi = item.get("yapi", "?")
                koken = item.get("koken", "?")
                f.write(f"{kelime:<20} | {kok:<15} | {ekler:<20} | {yapi:<12} | {koken:<12}\n")
                count += 1

        self.log_success(f"[bold]{count}[/bold] kelime -> [cyan]{config.KELIMELER_FILE}[/cyan]")

    def _save_yeni_kelimeler(self, yeni_kelimeler: list):
        """Üretilen yeni kelimeleri dosyaya ekleyerek kaydeder."""
        is_empty = not os.path.exists(config.YENI_KELIMELER_FILE) or os.path.getsize(config.YENI_KELIMELER_FILE) == 0
        
        with open(config.YENI_KELIMELER_FILE, "a", encoding="utf-8") as f:
            if is_empty:
                f.write("=" * 60 + "\n")
                f.write(" ÜRETİLEN YENİ KELİMELER\n")
                f.write(" Oluşturulma: Otomatik Pipeline\n")
                f.write("=" * 60 + "\n\n")
                f.write(f"{'Kelime':<25} | {'Kök':<15} | {'Ekler':<25} | {'Skor':<6} | {'Açıklama'}\n")
                f.write("-" * 100 + "\n")

            for item in yeni_kelimeler:
                kelime = item.get("kelime", "?")
                kok = item.get("kok", "?")
                ekler = item.get("ekler", "-")
                aciklama = item.get("aciklama", "")
                skor = f"%{item.get('skor', '?')}"
                f.write(f"{kelime:<25} | {kok:<15} | {ekler:<25} | {skor:<6} | {aciklama}\n")

        self.log_success(f"[bold]{len(yeni_kelimeler)}[/bold] yeni kelime -> [cyan]{config.YENI_KELIMELER_FILE}[/cyan]")

    def _save_cumleler(self, cumleler: list, paragraf: str):
        """Üretilen cümleleri dosyaya ekleyerek kaydeder."""
        is_empty = not os.path.exists(config.CUMLELER_FILE) or os.path.getsize(config.CUMLELER_FILE) == 0
        
        with open(config.CUMLELER_FILE, "a", encoding="utf-8") as f:
            if is_empty:
                f.write("=" * 60 + "\n")
                f.write(" ÜRETİLEN CÜMLELER VE PARAGRAF\n")
                f.write("=" * 60 + "\n\n")
            else:
                f.write("\n" + "=" * 40 + "\n")
                f.write(" YENİ ÇALIŞMA (Eklenenler)\n")
                f.write("=" * 40 + "\n\n")

            if cumleler:
                f.write("CÜMLELER:\n")
                f.write("-" * 40 + "\n")
                for i, cumle in enumerate(cumleler, 1):
                    f.write(f"{i}. {cumle}\n")
                f.write("\n")

            if paragraf:
                f.write("PARAGRAF:\n")
                f.write("-" * 40 + "\n")
                f.write(paragraf + "\n")

        self.log_success(f"Cümleler → [cyan]{config.CUMLELER_FILE}[/cyan]")
