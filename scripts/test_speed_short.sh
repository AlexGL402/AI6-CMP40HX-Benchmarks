#!/usr/bin/env bash
curl -s http://localhost:8085/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "user", "content": "Напиши короткую функцию сортировки пузырьком на Python и объясни её в двух предложениях."}
    ],
    "max_tokens": 1024,
    "temperature": 0.6
  }' | jq '{
    prompt_tokens_per_sec: .timings.prompt_per_second,
    gen_tokens_per_sec: .timings.predicted_per_second
  }'
