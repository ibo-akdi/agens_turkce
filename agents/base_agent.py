"""
BaseAgent - Tum Agent'larin Temel Sinifi
"""
import sys
import os
import io
import time
from abc import ABC, abstractmethod
from rich.console import Console
from rich.panel import Panel

console = Console(force_terminal=True, force_jupyter=False)


class BaseAgent(ABC):
    """Tum agent'larin miras aldigi soyut temel sinif."""

    def __init__(self, name: str, emoji: str, description: str):
        self.name = name
        self.emoji = emoji
        self.description = description
        self.start_time = None
        self.end_time = None

    def log(self, message: str, style: str = "cyan"):
        """Konsola bicimlenmis log mesaji yazar."""
        console.print(f"  [{style}]|[/{style}] {message}")

    def log_success(self, message: str):
        """Basari mesaji yazar."""
        self.log(f"[green][OK][/green] {message}", style="green")

    def log_warning(self, message: str):
        """Uyari mesaji yazar."""
        self.log(f"[yellow][!][/yellow] {message}", style="yellow")

    def log_error(self, message: str):
        """Hata mesaji yazar."""
        self.log(f"[red][X][/red] {message}", style="red")

    def run(self, data: dict) -> dict:
        """
        Agent'i calistirir. Baslangic/bitis loglamasini yapar.

        Args:
            data: Onceki agent'tan gelen veri

        Returns:
            Bir sonraki agent'a aktarilacak guncellenmis veri
        """
        console.print()
        console.print(Panel(
            f"[bold]{self.description}[/bold]",
            title=f"{self.emoji} {self.name}",
            border_style="bright_blue",
            padding=(0, 2),
        ))

        self.start_time = time.time()
        try:
            result = self.execute(data)
            self.end_time = time.time()
            elapsed = self.end_time - self.start_time
            self.log_success(f"Tamamlandi ({elapsed:.1f}s)")
            return result
        except Exception as e:
            self.end_time = time.time()
            self.log_error(f"HATA: {e}")
            raise

    @abstractmethod
    def execute(self, data: dict) -> dict:
        """
        Alt siniflarin implemente etmesi gereken asil calisma metodu.

        Args:
            data: Onceki agent'tan gelen veri

        Returns:
            Bir sonraki agent'a aktarilacak guncellenmis veri
        """
        pass
