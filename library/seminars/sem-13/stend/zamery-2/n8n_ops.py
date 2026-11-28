"""
Операции без модели — через узел n8n «Edit Image» (риск §6 плана проверен и закрыт
2026-11-28: GraphicsMagick на стенде есть, узел работает без ошибок; холст узла снят в
`n8n-screenshots-raw/` — см. README §«Шаг 0»).

Два минимальных воркфлоу на стенде (постоянные, под эту сессию и переиспользование):
  - crop      — webhook `s13-edit-test`      (workflow NiJexHP6okwOCbTK), Edit Image
                operation=crop, параметры позиции/размера берутся из тела формы
                (`positionX`/`positionY`/`width`/`height`, Number()-expression).
  - composite — webhook `s13-composite-test` (workflow qT7bFEervDkyVEtc), Edit Image
                operation=composite, накладывает второй файл (`data1`) на первый
                (`data0`) в точке (x,y) — используется для вклейки правки назад (вариант B)
                и для вклейки Pillow-заплатки (вариант C).

Оба отвечают HTTP-телом = бинарный PNG напрямую (responseMode=responseNode,
respondWith=binary) — без обхода через управляющий API/поллинг execution (в отличие от
`harness_call.py`, который читает ответ через `/executions/{id}` — тут задача узла
кончается раньше, воркфлоу короткий, поэтому `Respond to Webhook` успевает сработать
синхронно в одном HTTP-запросе).
"""
import requests

HOST = "https://n8n.lessons.tellian.io"
CROP_WEBHOOK = f"{HOST}/webhook/s13-edit-test"
COMPOSITE_WEBHOOK = f"{HOST}/webhook/s13-composite-test"


def crop(image_bytes, x, y, w, h, timeout=60):
    """Вырезать прямоугольник (x,y,w,h) операцией узла Edit Image (operation=crop)."""
    files = {"data": ("src.png", image_bytes, "image/png")}
    data = {"x": str(x), "y": str(y), "w": str(w), "h": str(h)}
    r = requests.post(CROP_WEBHOOK, files=files, data=data, timeout=timeout)
    r.raise_for_status()
    if r.headers.get("content-type", "").startswith("application/json"):
        raise RuntimeError(f"узел Edit Image (crop) вернул ошибку: {r.text}")
    return r.content


def composite(base_bytes, overlay_bytes, x, y, timeout=60):
    """Наложить overlay_bytes на base_bytes в точке (x,y) операцией узла Edit Image
    (operation=composite) — используется для вклейки правки обратно в исходный кадр."""
    files = {
        "data": ("base.png", base_bytes, "image/png"),
        "data ": ("overlay.png", overlay_bytes, "image/png"),  # второе поле той же формы
    }
    # requests не даёт два файла с одинаковым именем поля через dict — собираем вручную
    files = [
        ("data", ("base.png", base_bytes, "image/png")),
        ("data", ("overlay.png", overlay_bytes, "image/png")),
    ]
    data = {"x": str(x), "y": str(y)}
    r = requests.post(COMPOSITE_WEBHOOK, files=files, data=data, timeout=timeout)
    r.raise_for_status()
    if r.headers.get("content-type", "").startswith("application/json"):
        raise RuntimeError(f"узел Edit Image (composite) вернул ошибку: {r.text}")
    return r.content
