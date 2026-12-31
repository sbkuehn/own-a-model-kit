"""Ask the tuned model where a ticket belongs."""
import sys
from peft import AutoPeftModelForCausalLM
from transformers import AutoTokenizer

model = AutoPeftModelForCausalLM.from_pretrained("ticket-router")
tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen3-0.6B")

inputs = tokenizer(f"Ticket: {sys.argv[1]}\nQueue:", return_tensors="pt").to(model.device)
answer = model.generate(**inputs, max_new_tokens=5, do_sample=False)
print(tokenizer.decode(answer[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True).strip())
