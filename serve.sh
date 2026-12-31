#!/usr/bin/env bash
# Serve the tuned model as an API. Needs Linux, an NVIDIA GPU, and: pip install vllm
# Listens on this machine only, because this command sets up no login.
set -euo pipefail
vllm serve Qwen/Qwen3-0.6B --host 127.0.0.1 --enable-lora \
  --lora-modules ticket-router=./ticket-router --max-lora-rank 8
