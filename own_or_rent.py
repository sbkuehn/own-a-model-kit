"""How many requests a month before my own GPU beats the API?"""
HOURS = 730                          # hours in a month
TOKENS_IN, TOKENS_OUT = 3_000, 500   # per request. Change these first.
PEOPLE = 40 * 100                    # 40 hours of care a month at $100 an hour

GPU = {                              # dollars per hour for the whole machine
    "RunPod H100": 2.89,
    "AWS p5.4xlarge": 6.88,
    "Azure NC40ads H100 v5": 6.98,
    "GCP a3-highgpu-8g (8 GPUs)": 11.07 * 8,
}
API = {                              # dollars per million tokens: input, output
    "Claude Opus 5.6": (4.00, 20.00),
    "Claude Sonnet 5.6": (2.00, 10.00),
    "Qwen3.8-27B, hosted": (0.15, 1.875),
    "Claude Haiku 5.5": (0.10, 0.50),
}

for gpu, hourly in GPU.items():
    monthly = hourly * HOURS + PEOPLE
    print(f"\n{gpu}: ${hourly * HOURS:,.0f} GPU + ${PEOPLE:,} people = ${monthly:,.0f} a month")
    for name, (cost_in, cost_out) in API.items():
        per_request = (TOKENS_IN * cost_in + TOKENS_OUT * cost_out) / 1_000_000
        requests = monthly / per_request
        speed = requests * (TOKENS_IN + TOKENS_OUT) / (HOURS * 3600)
        print(f"  vs {name:20} {requests:>12,.0f} requests {speed:>8,.0f} tokens/sec")
