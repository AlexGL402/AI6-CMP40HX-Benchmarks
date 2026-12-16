import json, os, subprocess, time, urllib.request

URL = "http://localhost:8085/v1/chat/completions"
WORKDIR = "/home/ai6/agent_fastapi_test"

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Создать или перезаписать файл",
            "parameters": {
                "type": "object",
                "properties": {"path": {"type": "string"}, "content": {"type": "string"}},
                "required": ["path", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "run_cmd",
            "description": "Выполнить shell-команду в рабочей директории и получить stdout/stderr/код возврата",
            "parameters": {
                "type": "object",
                "properties": {"command": {"type": "string"}, "background": {"type": "boolean"}},
                "required": ["command"]
            }
        }
    }
]

messages = [
    {
        "role": "user",
        "content": (
            f"В папке {WORKDIR} создай мини-проект на FastAPI (main.py с Pydantic-моделью User и эндпоинтами "
            f"GET /health и POST /users, а также test_main.py для pytest). "
            f"Запусти pytest через run_cmd, убедись что тесты зелёные, затем запусти uvicorn в фоне "
            f"на порту 8085 (если порт занят — сам поймай ошибку и перезапусти на 8096) и проверь curl -s http://localhost:8096/health."
        )
    }
]

t0 = time.time()
for step in range(1, 12):
    req = urllib.request.Request(
        URL,
        data=json.dumps({"messages": messages, "tools": TOOLS, "temperature": 0.2}).encode(),
        headers={"Content-Type": "application/json"}
    )
    resp = json.loads(urllib.request.urlopen(req, timeout=300).read())
    msg = resp["choices"][0]["message"]
    messages.append(msg)

    if not msg.get("tool_calls"):
        print(f"\n✅ Агент завершил цикл за {step} шагов ({time.time() - t0:.1f} сек):\n{msg.get('content')}")
        break

    for tc in msg["tool_calls"]:
        fn = tc["function"]["name"]
        args = json.loads(tc["function"]["arguments"])
        print(f"[Шаг {step}] {fn}: {args.get('path') or args.get('command')}")

        if fn == "write_file":
            os.makedirs(os.path.dirname(args["path"]), exist_ok=True)
            with open(args["path"], "w", encoding="utf-8") as f:
                f.write(args["content"])
            res = f"OK: записано {len(args['content'])} байт"
        elif fn == "run_cmd":
            os.makedirs(WORKDIR, exist_ok=True)
            if args.get("background"):
                subprocess.Popen(args["command"], shell=True, cwd=WORKDIR, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                time.sleep(2)
                res = "Фоновый процесс запущен"
            else:
                p = subprocess.run(args["command"], shell=True, cwd=WORKDIR, capture_output=True, text=True, timeout=60)
                res = f"exit={p.returncode}\nstdout:\n{p.stdout}\nstderr:\n{p.stderr}"

        messages.append({"role": "tool", "tool_call_id": tc["id"], "content": res})
