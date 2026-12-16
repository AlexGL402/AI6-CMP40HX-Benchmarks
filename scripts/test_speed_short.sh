#!/usr/bin/env bash
curl -s http://localhost:8085/v1/chat/completions -H "Content-Type: application/json" \
  -d '{"messages":[{"role":"user","content":"Напиши bubble_sort на Python и объясни в 2 предложениях."}],"max_tokens":1024,"temperature":0.6}' \
  | jq '{prompt_tok_s: .timings.prompt_per_second, gen_tok_s: .timings.predicted_per_second}'
