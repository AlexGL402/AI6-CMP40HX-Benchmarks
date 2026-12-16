#!/usr/bin/env bash
curl -s http://localhost:8085/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "user", "content": "Проверь свободное место на диске /home/ai6 и список файлов в текущей директории."}
    ],
    "tools": [
      {
        "type": "function",
        "function": {
          "name": "run_shell",
          "description": "Выполнить bash-команду в системе",
          "parameters": {
            "type": "object",
            "properties": {"command": {"type": "string"}},
            "required": ["command"]
          }
        }
      }
    ],
    "temperature": 0.2
  }' | jq '{
    tool_calls: .choices[0].message.tool_calls,
    prompt_speed: .timings.prompt_per_second,
    gen_speed: .timings.predicted_per_second
  }'
