"""What's inside an open-weight model? Mostly numbers."""
from transformers import AutoModelForCausalLM

model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen3-0.6B")
print(f"{model.num_parameters():,} numbers")
print(model.model.layers[0].self_attn.q_proj.weight)
