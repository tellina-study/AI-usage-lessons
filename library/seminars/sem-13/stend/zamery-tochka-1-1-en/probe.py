# -*- coding: utf-8 -*-
"""Дешёвый пробный вызов ПЕРЕД тратой бюджета — протокол [#361-1]/[#361-2]
(notes/mcp-limitations.md): шлюз отдаёт 200 с телом ошибки, а не HTTP-ошибку, так что
живость ключа и наличие кредитов проверяются только настоящим вызовом. Берём самую
дешёвую модель тройки и тривиальный промт."""
import json
from pathlib import Path
import images_api as iapi

TAG = "probe-connectivity-en"
png, usage, meta = iapi.generate("openai/gpt-5.4-image-2", "a plain blue circle on white", tag=TAG)
out = Path("raw/renders") / f"{TAG}.png"
out.write_bytes(png)
print(json.dumps({"bytes": len(png), "cost": usage.get("cost"), "meta": meta},
                 ensure_ascii=False, indent=2))
