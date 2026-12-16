import json, time, urllib.request, urllib.error

URL = "http://localhost:8085/v1/chat/completions"

lines = []
for i in range(1, 351):
    if i == 175:
        lines.append(
            f"[2026-12-17 03:{i%60:02d}:12] CRITICAL_KERNEL_EVENT node=ai6-worker-02 "
            f"incident_id=INC-9482-OMEGA secret_token=ALMATY-CMP40HX-7741 "
            f"status=RECOVERED latency_ms=14.2"
        )
    else:
        lines.append(
            f"[2026-12-17 02:{i%60:02d}:{(i*7)%60:02d}] INFO telemetry_sync "
            f"node=ai6-worker-{(i%4)+1:02d} gpu0_temp={44+(i%12)}C gpu1_temp={52+(i%14)}C "
            f"vram_alloc={5120+(i%800)}MB pcie_tx={120+(i%50)}MB/s queue_depth={i%9} "
            f"checksum=8f9a{i:04d}bc72e104d9a"
        )

haystack = "\n".join(lines)
prompt = (
    f"Ниже приведён сырой дамп системных логов кластера ({len(lines)} записей). "
    f"Найди единственную запись уровня CRITICAL_KERNEL_EVENT, выпиши точные значения "
    f"incident_id, secret_token и node, а также сделай краткий вывод в 1 предложение.\n\n"
    f"{haystack}"
)

payload = {
    "messages": [{"role": "user", "content": prompt}],
    "max_tokens": 512,
    "temperature": 0.1
}

print(f"📦 Отправляем запрос ({len(lines)} строк, ~{len(prompt)//3} токенов)...")
t0 = time.time()
req = urllib.request.Request(
    URL,
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"}
)

try:
    resp = json.loads(urllib.request.urlopen(req, timeout=600).read())
except urllib.error.HTTPError as e:
    print("❌ Ошибка сервера:", e.code, e.read().decode("utf-8", errors="ignore"))
    raise SystemExit(1)

elapsed = time.time() - t0
usage = resp.get("usage", {})
timings = resp.get("timings", {})
msg = resp["choices"][0]["message"]

print(f"\n⏱ Общее время: {elapsed:.1f} сек")
print(f"📥 Входных токенов (prompt): {usage.get('prompt_tokens')}")
print(f"📤 Выходных токенов (completion): {usage.get('completion_tokens')}")
print(f"⚡ Скорость чтения промпта (prefill): {timings.get('prompt_per_second', 0):.2f} tok/s")
print(f"🚀 Скорость генерации (decode): {timings.get('predicted_per_second', 0):.2f} tok/s")
print("\n📝 Ответ модели:\n" + "-" * 40)
print(msg.get("content"))
