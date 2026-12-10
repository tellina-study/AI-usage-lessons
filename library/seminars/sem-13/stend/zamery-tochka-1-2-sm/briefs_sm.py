"""Рычаг такта 1.2: тот же трудный бриф плюс одна строка с габаритами числом.

База (`../zamery-tochka-1-2/briefs.py::BRIEF_HARD`) НЕ переписывается — она импортируется
из побайтовой копии `briefs.py` (md5 сверен с базой), и к ней приклеивается ровно одна
добавленная строка. Поэтому «тот же бриф плюс строка» — проверяемое утверждение, а не
обещание: `BRIEF_HARD_SM.startswith(BRIEF_HARD)` истинно по построению (проверяется
assert'ом ниже и печатается в журнал прогона).

Зачем замер: база подавала вариант A как «перечислить размеры в сантиметрах в запросе», но
в BRIEF_HARD сантиметров НЕТ — только "at their real scale relative to each other". Этот
прогон даёт настоящее число той формулировке, которой приписали результат базы.
"""

from briefs import BRIEF_HARD, MODELS, REPEATS  # noqa: F401  (тройка и повторы — те же)

# Добавленная строка — дословно, фиксируется раз и не меняется между вызовами.
DOBAVLENNAYA_STROKA = (
    " Real dimensions of the objects, to be respected in the frame: mug 10 cm tall, "
    "pen 14.5 cm long, A5 notebook 21 cm tall, backpack 45 cm tall."
)

BRIEF_HARD_SM = BRIEF_HARD + DOBAVLENNAYA_STROKA

assert BRIEF_HARD_SM.startswith(BRIEF_HARD), "база брифа изменена — сопоставимость сломана"
assert BRIEF_HARD_SM[len(BRIEF_HARD):] == DOBAVLENNAYA_STROKA

BRIEFS_SM = {"hard_sm": BRIEF_HARD_SM}
