# 2× NVIDIA CMP 40HX + Xeon E5-2650 v2 — LLM Benchmarks (Qwen4-35B-A3B & Qwen3)

Реальные тесты производительности бюджетного локального ИИ-сервера (16 ГБ VRAM суммарно + 64 ГБ DDR3 RAM) в `llama.cpp` и `vLLM`.

## Конфигурация стенда
* **GPU:** 2× NVIDIA CMP 40HX (8 ГБ GDDR6 каждая, архитектура Turing `sm_75`, сток без анлока)
* **CPU:** Intel Xeon E5-2650 v2 (8 ядер / 16 потоков, Ivy Bridge, AVX + F16C без AVX2/BMI2)
* **RAM:** 64 ГБ DDR3 (4-канальный режим)
* **OS / CUDA:** Ubuntu 24.04 LTS, NVIDIA Driver 615.71, CUDA 13.4

---

## Сводная таблица результатов

| Модель | Движок / Квант | Режим памяти | Контекст | Prefill (чтение) | Decode (генерация) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Qwen4-35B-A3B** | `llama.cpp` (`IQ4_XS`, 30 ГБ) | Гибрид (GPU + RAM) | 8 192 | ~30.6 tok/s | **24.6 – 27.7 tok/s** |
| **Qwen4-35B-A3B** | `llama.cpp` (`IQ4_XS`, 30 ГБ) | Гибрид (GPU + RAM) | **31 215 / 32 768** | **76.31 tok/s** | **24.02 tok/s** |
| **Qwen3-8B-AWQ** | `vLLM` (TP=2, 1 поток) | 100% VRAM (2× GPU) | 12 288 | 76.7 tok/s | **15.52 tok/s** |
| **Qwen3-8B-AWQ** | `vLLM` (TP=2, 12 потоков) | 100% VRAM (2× GPU) | 12 288 | 129.9 tok/s | **72.96 tok/s (agg)** |

### Ключевые выводы из тестов
1. **Нулевая деградация на 31K контексте:** На `Qwen4-35B-A3B` при заполнении окна 32K на 95% (`31 215` токенов, Needle-in-a-Haystack) скорость генерации осталась на уровне **24.02 tok/s**, а точность поиска — 100%.
2. **Температуры и потребление:** В гибридном режиме карты работают в щадящем режиме (`43–61°C`, `50–71 Вт` на карту при лимите 165 Вт).

---

## Сборка `llama.cpp` под старые Xeon (Ivy Bridge, без AVX2 и BMI2)
На процессорах Xeon E5 v2 стандартная сборка падает с `Illegal instruction` на инструкции `shlx` (`BMI2`). Решение:

```bash
cmake -B build \
  -DGGML_CUDA=ON \
  -DCMAKE_CUDA_ARCHITECTURES=75 \
  -DGGML_BACKEND_DL=OFF \
  -DGGML_NATIVE=OFF \
  -DGGML_BMI2=OFF \
  -DGGML_AVX=ON \
  -DGGML_F16C=ON \
  -DGGML_AVX2=OFF \
  -DGGML_FMA=OFF \
  -DCMAKE_C_FLAGS="-march=ivybridge -mno-bmi -mno-bmi2" \
  -DCMAKE_CXX_FLAGS="-march=ivybridge -mno-bmi -mno-bmi2"
cmake --build build --config Release -j \$(nproc) --target llama-server
```

## Оптимальный запуск `Qwen4-35B-A3B` в режиме агента (32K контекст)
```bash
./build/bin/llama-server \
  -m /home/ai6/models/qwen4/Qwen4-35B-A3B-IQ4_XS.gguf \
  --host 0.0.0.0 --port 8085 \
  --agent \
  --allow-unauthenticated-tools \
  --cors-origins "*" \
  -c 32768 \
  -np 1 \
  --split-mode layer \
  -ot ".ffn_.*_exps.=CPU" \
  -ctk q8_0 -ctv q8_0 \
  -fa on \
  -ub 2048 \
  -t 8
```

---

## Набор тестовых скриптов (`scripts/`)
* `scripts/test_speed_short.sh` — базовый замер скорости генерации и prefill на коротком запросе.
* `scripts/test_parallel_tools.sh` — проверка параллельного вызова инструментов (Parallel Tool Calling).
* `scripts/run_snake_agent.py` — автономный агентский цикл генерации и сохранения веб-приложения (`10.7 KB` HTML5 Canvas).
* `scripts/test_long_context.py` — стресс-тест Needle-in-a-Haystack на **31 215 токенов** (95% от окна 32K).

---

## Автономный кодинг-тест: FastAPI + Pytest + Self-Healing (`scripts/test_fastapi_agent.py`)
* **Время выполнения:** `240.3 сек` (11 шагов, без участия человека).
* **Проверенные навыки агента:**
  1. Параллельная генерация `main.py` (Pydantic + валидация дубликатов `409`) и `test_main.py` (5 тестов `TestClient`).
  2. Автоматическая установка отсутствующих зависимостей с обходом PEP 668 (`--break-system-packages`).
  3. Обнаружение конфликта занятого порта `8085`, самовосстановление после сбоя `pkill -f` и запуск `uvicorn` на свободном порту `8096`.
  4. Валидация рабочих эндпоинтов `GET /health` и `POST /users` через `curl`.

---

## Эталонный замер `llama-bench` (`build d521ac526 / 13156`)
Оборудование: `2× NVIDIA CMP 40HX (Total VRAM: 15606 MiB, compute capability 7.5)` + `Xeon E5-2650 v2 (8 threads)`.

| model | size | params | backend | ngl | fa | ot | test | t/s |
| :--- | ---: | ---: | :--- | ---: | ---: | :--- | ---: | ---: |
| qwen4exp 35B.A3B IQ4_XS - 4.25 bpw | 30.00 GiB | 56.38 B | CUDA | 99 | 1 | `.ffn_.*_exps.=CPU` | pp512 | **40.89 ± 1.07** |
| qwen4exp 35B.A3B IQ4_XS - 4.25 bpw | 30.00 GiB | 56.38 B | CUDA | 99 | 1 | `.ffn_.*_exps.=CPU` | pp2048 | **43.23 ± 0.38** |
| qwen4exp 35B.A3B IQ4_XS - 4.25 bpw | 30.00 GiB | 56.38 B | CUDA | 99 | 1 | `.ffn_.*_exps.=CPU` | tg128 | **25.29 ± 0.10** |
