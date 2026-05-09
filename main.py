"""
Turkce NLP Cok-Ajanli Sistem - Ana Orkestrator

Pipeline sirasi:
  1. Navigation Agent      -> Wikipedia'da konu arama
  2. Extraction Agent      -> Kelime cikarma
  3. Morphology Agent      -> Kok-ek ayrimi (Groq API)
  4. Quality Control Agent -> Morfoloji dogrulama (Groq API)
  5. Pattern Learning Agent -> Ek kaliplari ogrenme (Groq API)
  6. Word Generation Agent -> Yeni kelime uretimi (Groq API)
  7. Storage Agent          -> Dosyaya kaydetme
  8. Sentence Generation Agent -> Cumle uretimi (Groq API)
  9. Storage Agent (2. calisma) -> Cumleleri kaydetme

Kullanim:
  python main.py
"""
import sys
import os
import io
import time

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from agents import (
    NavigationAgent,
    ExtractionAgent,
    MorphologyAgent,
    QualityControlAgent,
    PatternLearningAgent,
    WordGenerationAgent,
    ScoringAgent,
    StorageAgent,
    SentenceGenerationAgent,
)

# Windows UTF-8 console output fix
if sys.platform == "win32":
    _utf8_out = io.TextIOWrapper(
        open(sys.stdout.fileno(), "wb", closefd=False),
        encoding="utf-8",
        errors="replace",
        line_buffering=True,
    )
    console = Console(file=_utf8_out, force_terminal=True, force_jupyter=False)
else:
    console = Console()


def print_banner():
    """Baslangic banneri yazdirir."""
    banner = Text()
    banner.append("[TR] TURKCE NLP COK-AJANLI SISTEM\n", style="bold bright_white")
    banner.append("-" * 42 + "\n", style="bright_blue")
    banner.append("Wikipedia > Kelime > Morfoloji > Kalite Kontrol\n", style="dim")
    banner.append("> Kalip Ogrenme > Kelime Uretimi > Cumle Uretimi\n", style="dim")
    banner.append("-" * 42 + "\n", style="bright_blue")
    banner.append("Motor: Groq LLM API (Llama 3.3 70B)\n", style="dim cyan")

    console.print(Panel(
        banner,
        border_style="bright_blue",
        padding=(1, 2),
    ))


def print_summary(data: dict, total_time: float):
    """Pipeline sonuc ozetini yazdirir."""
    console.print()
    console.print(Panel(
        "[bold bright_white]PIPELINE SONUC OZETI[/bold bright_white]",
        border_style="bright_green",
        padding=(0, 2),
    ))

    # Ozet tablosu
    table = Table(show_header=True, header_style="bold cyan", border_style="bright_blue")
    table.add_column("Metrik", style="bold")
    table.add_column("Deger", style="green")

    table.add_row("Konu", data.get("konu", "?"))
    table.add_row("Wikipedia Makalesi", data.get("wiki_title", "?"))
    table.add_row("Cekilen Kelime", str(len(data.get("kelimeler", []))))
    table.add_row("Analiz Edilen", str(len(data.get("morfoloji", []))))
    table.add_row("Ogrenilen Kalip", str(len(data.get("ek_kaliplari", []))))
    table.add_row("Uretilen Yeni Kelime", str(len(data.get("yeni_kelimeler", []))))
    table.add_row("Uretilen Cumle", str(len(data.get("cumleler", []))))
    table.add_row("Toplam Sure", f"{total_time:.1f} saniye")

    console.print(table)

    # Dosya bilgileri
    console.print()
    console.print("[bold]Kaydedilen Dosyalar:[/bold]")
    console.print("  * data/kelimeler.txt     - Morfolojik analiz")
    console.print("  * data/yenikelimeler.txt - Uretilen kelimeler")
    console.print("  * data/cumleler.txt      - Cumleler ve paragraf")
    console.print()


def main():
    """Ana pipeline'i calistirir."""
    print_banner()

    # Pipeline veri sozlugu (agent'lar arasi veri aktarimi)
    data = {}

    # Agent'lari sirayla olustur
    agents = [
        NavigationAgent(),        # 1. Wikipedia'da arama
        ExtractionAgent(),        # 2. Kelime cikarma
        MorphologyAgent(),        # 3. Kok-ek analizi
        QualityControlAgent(),    # 4. Dogrulama
        PatternLearningAgent(),   # 5. Kalip ogrenme
        WordGenerationAgent(),    # 6. Kelime uretimi
        ScoringAgent(threshold=80),# 7. Dogruluk Kontrol
        StorageAgent(),           # 8. Kaydetme (kelimeler + yeni kelimeler)
        SentenceGenerationAgent(),# 9. Cumle uretimi
        StorageAgent(),           # 10. Kaydetme (cumleler)
    ]

    total_start = time.time()

    # Pipeline'i calistir
    for i, agent in enumerate(agents, 1):
        step_label = f"Adim {i}/{len(agents)}"
        console.print(f"\n[dim]{'-' * 50}[/dim]")
        console.print(f"[bold bright_blue]{step_label}[/bold bright_blue]")

        try:
            data = agent.run(data)
        except Exception as e:
            console.print(f"\n[bold red]HATA ({agent.name}):[/bold red] {e}")
            import traceback
            traceback.print_exc()
            console.print("[dim]Pipeline durduruluyor...[/dim]")
            sys.exit(1)

    total_time = time.time() - total_start

    # Sonuc ozeti
    print_summary(data, total_time)
    console.print("[bold bright_green][OK] Pipeline basariyla tamamlandi![/bold bright_green]\n")


if __name__ == "__main__":
    main()
