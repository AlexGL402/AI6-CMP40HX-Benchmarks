#!/usr/bin/env bash
/home/ai6/llama.cpp/build/bin/llama-bench \
  -m /home/ai6/models/qwen4/Qwen4-35B-A3B-IQ4_XS.gguf \
  -p 512,2048 \
  -n 128 \
  -ngl 99 \
  -sm layer \
  -ot ".ffn_.*_exps.=CPU" \
  -fa 1 \
  -t 8 \
  -o md
