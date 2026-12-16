#!/usr/bin/env bash
curl -s http://localhost:8085/v1/chat/completions -H "Content-Type: application/json" \
  -d '{"messages":[{"role":"user","content":"Проверь место в /home/ai6 и файлы в текущей папке."}],"tools":[{"type":"function","function":{"name":"run_shell","parameters":{"type":"object","properties":{"command":{"type":"string"}},"required":["command"]}}}],"temperature":0.2}' \
  | jq '{tool_calls: .choices[0].message.tool_calls, gen_tok_s: .timings.predicted_per_second}'
