"""Compatibility import for existing launch scripts (actual code lives in src/backend)."""
from pathlib import Path

__path__ = [str(Path(__file__).resolve().parents[1] / "src" / "backend" / "chatbot")]
