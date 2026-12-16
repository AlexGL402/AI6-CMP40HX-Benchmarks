import json, os, urllib.request

URL = "http://localhost:8085/v1/chat/completions"
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Записать готовый HTML-код в файл",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "content": {"type": "string"}
                },
                "required": ["path", "content"]
            }
        }
    }
]

messages = [
    {
        "role": "user",
        "content": "Создай и запиши в файл /home/ai6/snake_test/index.html красивую однофайловую игру Змейка на HTML5 Canvas (с <meta charset=\"utf-8\">, неоновым стилем, счётом, рекордом в localStorage, кнопками выбора скорости, паузой и рестартом). Вызови инструмент write_file."
    }
]

print("⏳ Ждём генерацию от Qwen4-35B-A3B (около 1-2 минут)...")
for _ in range(4):
    req = urllib.request.Request(
        URL,
        data=json.dumps({"messages": messages, "tools": TOOLS, "temperature": 0.2}).encode(),
        headers={"Content-Type": "application/json"}
    )
    msg = json.loads(urllib.request.urlopen(req, timeout=300).read())["choices"][0]["message"]
    messages.append(msg)

    if not msg.get("tool_calls"):
        print("✅ Готово:", msg.get("content"))
        break

    for tc in msg["tool_calls"]:
        args = json.loads(tc["function"]["arguments"])
        path = args.get("path", "/home/ai6/snake_test/index.html")
        content = args.get("content", "")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"💾 Агент записал файл: {path} ({len(content)} байт)")
        messages.append({"role": "tool", "tool_call_id": tc["id"], "content": "Файл успешно записан."})
