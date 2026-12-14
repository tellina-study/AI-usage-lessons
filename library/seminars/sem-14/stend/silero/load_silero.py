import time, torch, sys
t0 = time.time()
# Прямая загрузка модели ru v3 (без torch.hub.load, который требует git-клон репозитория
# snakers4/silero-models; используем прямой jit-архив, путь из документации проекта)
model, example_text = torch.hub.load(
    repo_or_dir='snakers4/silero-models',
    model='silero_tts',
    language='ru',
    speaker='v3_1_ru',
    trust_repo=True,
)
t1 = time.time()
print("ЗАГРУЗКА МОДЕЛИ:", round(t1 - t0, 2), "сек")
print("пример текста из репозитория:", example_text)
print(type(model))
