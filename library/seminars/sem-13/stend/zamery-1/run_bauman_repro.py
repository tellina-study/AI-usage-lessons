"""Доп. честные прогоны того же промта Баумана (issue #358) — только
`openai/gpt-5.4-image-2`, модель с самой высокой исторической долей расхождений на
трудном случае (3/10, см. README.md). Цель — та же методика, что `run_repro.py`:
несколько реальных повторов одного промта, отчёт по всем честно, не охота за
единственным «удачным» провалом. Сохраняет run2/run3, не перезаписывает run1
(тот уже в bauman-openai_gpt-5.4-image-2.png)."""
import time

from run_bauman import build_prompt, call_once, save_data_url, FIO, NUMBER
from names import COURSE_NAME, DATE

MODEL = "openai/gpt-5.4-image-2"


def main():
    prompt = build_prompt(COURSE_NAME, FIO, DATE, NUMBER)
    for run in (2, 3):
        attempt = 0
        result = None
        while attempt < 2:
            attempt += 1
            try:
                result = call_once(MODEL, prompt)
                if result["data_url"]:
                    break
            except Exception as e:
                result = {"exception": str(e)}
            time.sleep(2)
        if result and result.get("data_url"):
            path = f"raw/bauman-openai_gpt-5.4-image-2-run{run}.png"
            save_data_url(result["data_url"], path)
            print(f"OK run{run} cost={result['cost']} wall={result['wall_s']}s -> {path}")
        else:
            print(f"FAIL run{run} -> {result}")
        time.sleep(1)


if __name__ == "__main__":
    main()
