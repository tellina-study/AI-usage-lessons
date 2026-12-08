"""
Пробный дешёвый вызов `/api/v1/images` для протокола [#361-1]: каждая следующая сессия,
планирующая реальный вызов, делает СВОЙ пробный вызов именно через images-эндпоинт
(не chat/completions), не доверяя чужой проверке.
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "zamery-2"))
import images_api

HERE = Path(__file__).parent

png_bytes, usage, meta = images_api.generate(
    "google/gemini-3.1-flash-image",
    "A simple flat teal circle on white background, no text.",
    tag="probe-connectivity",
)

out_path = HERE / "raw" / "probe-connectivity.png"
out_path.write_bytes(png_bytes)

print("PNG_BYTES_LEN", len(png_bytes))
print("USAGE", usage)
print("META", meta)
print("SAVED", out_path)
