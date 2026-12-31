"""Teach a small open model to route tickets. Saves a LoRA adapter to ./ticket-router"""
import torch
from datasets import load_dataset
from peft import LoraConfig
from trl import SFTConfig, SFTTrainer

rows = load_dataset("json", data_files="tickets.jsonl", split="train")
rows = rows.map(
    lambda r: {"prompt": f"Ticket: {r['text']}\nQueue:", "completion": f" {r['queue']}"},
    remove_columns=rows.column_names,
)

trainer = SFTTrainer(
    model="Qwen/Qwen3-0.6B",
    train_dataset=rows,
    peft_config=LoraConfig(r=8, lora_alpha=16, target_modules="all-linear", task_type="CAUSAL_LM"),
    args=SFTConfig(
        output_dir="ticket-router",
        num_train_epochs=10,
        per_device_train_batch_size=2,
        learning_rate=2e-4,
        logging_steps=5,
        bf16=torch.cuda.is_available(),   # laptops without an NVIDIA GPU need this off
        report_to="none",
    ),
)
trainer.model.print_trainable_parameters()
trainer.train()
trainer.save_model("ticket-router")
