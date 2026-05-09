"""
Word Generation Agent — Yeni Kelime Üretimi
Öğrenilen ek kalıplarını kullanarak mevcut köklere yeni ekler ekler.
Uydurma kelime üretmez, Türkçede gerçekten var olan/olabilecek kelimeler üretir.
"""
import json
import re
from agents.base_agent import BaseAgent
from utils.groq_client import GroqClient
import config


class WordGenerationAgent(BaseAgent):
    """Mevcut köklere yeni ekler ekleyerek kelime üreten agent."""

    def __init__(self):
        super().__init__(
            name="Word Generation Agent",
            emoji="[GEN]",
            description="Öğrenilen kalıplarla yeni kelimeler üretiyor...",
        )
        self.groq = GroqClient()

    def execute(self, data: dict) -> dict:
        morfoloji = data.get("morfoloji", [])
        ek_kaliplari = data.get("ek_kaliplari", [])

        if not morfoloji:
            raise ValueError("Kelime üretimi için morfolojik veri yok!")

        self.log(f"{len(morfoloji)} kök ve {len(ek_kaliplari)} kalıp kullanılacak...")

        # Groq ile kelime üretimi
        yeni_kelimeler = self._generate_words(morfoloji, ek_kaliplari)

        self.log_success(f"[bold]{len(yeni_kelimeler)}[/bold] yeni kelime üretildi")

        for item in yeni_kelimeler:
            kelime = item.get("kelime", "?")
            kok = item.get("kok", "?")
            ekler = item.get("ekler", "?")
            self.log(f"  [bold green]{kelime}[/bold green] <- {kok} + {ekler}")

        data["yeni_kelimeler"] = yeni_kelimeler
        return data

    def _generate_words(self, morfoloji: list, ek_kaliplari: list) -> list:
        """Groq ile yeni kelime üretimi yapar."""
        kokler = [m.get("kok", m.get("kelime", "")) for m in morfoloji]
        kokler_str = ", ".join(kokler)
        kaliplar_str = json.dumps(ek_kaliplari, ensure_ascii=False, indent=2)

        system_prompt = f"""Sen bir Türkçe kelime türetme uzmanısın.
Görevin, verilen köklerden Türkçe dilbilgisi kurallarına uygun yeni kelimeler türetmektir.

KESİNLİKLE UYULMASI GEREKEN KURALLAR:
1. Uydurma kelime üretmek YASAK — sadece Türkçede gerçekten kullanılan kelimeler
2. Ünlü uyumuna (büyük ve küçük) %100 uyum
3. Ünsüz benzeşmesine uyum
4. Ek sırası: KÖK → Yapım Ekleri → Çekim Ekleri (ASLA tersi olmaz)
5. Her üretilen kelime mantıklı olmalı

EK TİPLERİ:
- İsimden isim: -lık/-lik, -cı/-ci, -lı/-li, -sız/-siz
- İsimden fiil: -la/-le, -laş/-leş
- Fiilden isim: -ma/-me, -ıcı/-ici, -ım/-im, -ış/-iş
- Fiilden fiil: -ıl/-il (edilgen), -ış/-iş (işteş), -tır/-tir (ettirgen)
- Çekim ekleri: -lar/-ler, -ın/-in, -da/-de, -dan/-den, -a/-e

En az {config.MIN_YENI_KELIME_SAYISI} kelime üret.

ZORUNLU ÇIKTI FORMATI (JSON dizisi):
[
  {{"kelime": "öğretmenlik", "kok": "öğret", "ekler": "-men + -lik", "aciklama": "öğretmen olma durumu"}},
  ...
]

SADECE JSON dizisi döndür."""

        user_prompt = f"""Kökler: {kokler_str}

Öğrenilen ek kalıpları:
{kaliplar_str}

Bu köklere uygun ekler ekleyerek Türkçede GERÇEKTEN KULLANILAN en az {config.MIN_YENI_KELIME_SAYISI} yeni kelime türet.

ÖNEMLİ: Orijinal kelime listesindeki kelimelerle AYNI kelimeyi üretme. Farklı ek kombinasyonları kullan.

SADECE JSON dizisi döndür."""

        response = self.groq.chat(system_prompt, user_prompt, temperature=0.5)

        try:
            cleaned = response.strip()
            cleaned = re.sub(r'^```(?:json)?\s*', '', cleaned)
            cleaned = re.sub(r'\s*```$', '', cleaned)
            results = json.loads(cleaned)
            if isinstance(results, list):
                return results
        except json.JSONDecodeError:
            self.log_warning("Kelime üretim yanıtı parse edilemedi")
            return []

        return []
