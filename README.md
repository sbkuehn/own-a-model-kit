# own-a-model-kit

Companion code for my post, **I Want to Own the Model: The Case for Open Weights**, on [Wrong Roads Worth Taking](https://wrongroadsworthtaking.com).

Shannon Eldridge-Kuehn, December 31, 2026

Download a small open-weight model, teach it to route support tickets, then work out whether owning one beats paying for an API. Steps 1 through 6 run on an ordinary laptop. Step 7 needs a Linux machine with an NVIDIA GPU. Step 8 is just math.

## What's here

| File | What it does | Used in |
| --- | --- | --- |
| `requirements.txt` | The Python packages you need | Step 2 |
| `peek.py` | Downloads Qwen3-0.6B and shows you the numbers inside | Step 3 |
| `tickets.jsonl` | Six sample tickets, each with the right queue | Step 4 |
| `train.py` | Trains a LoRA adapter on those tickets | Step 5 |
| `ask.py` | Asks your tuned model where a new ticket belongs | Step 6 |
| `serve.sh` | Serves the model as an API with vLLM | Step 7 |
| `own_or_rent.py` | Break-even math for RunPod, AWS, Azure, and Google Cloud | Step 8 |

## Step 1: Install Python and Git

You need Python 3.11 or newer, plus several gigabytes of free disk for the packages and the model.

**Mac** (Apple silicon), with [Homebrew](https://brew.sh):

```bash
brew install python@3.13 git
python3.13 --version
```

**Windows**, in PowerShell:

```powershell
winget install --id Python.Python.3.13 -e
winget install --id Git.Git -e
```

Close PowerShell, open a new window, then check the install:

```powershell
py -3.13 --version
```

**Linux** (Ubuntu or Debian):

```bash
sudo apt update
sudo apt install -y python3 python3-venv git
python3 --version
```

If that last command shows something older than 3.11, install a newer Python before you go on.

## Step 2: Get the code and install the packages

The virtual environment keeps these packages away from everything else on your machine.

**Mac:**

```bash
git clone https://github.com/sbkuehn/own-a-model-kit.git
cd own-a-model-kit
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**Linux:** use the same commands with `python3` in place of `python3.13`.

**Windows:**

```powershell
git clone https://github.com/sbkuehn/own-a-model-kit.git
cd own-a-model-kit
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell refuses to run the activate script, allow scripts for this window only, then run the activate line again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
```

Have an NVIDIA card in that Windows machine? Install torch first with the command from [PyTorch's setup page](https://pytorch.org/get-started/locally/). Without one, skip that part. Either way, finish with:

```powershell
pip install -r requirements.txt
```

You should see `(.venv)` at the start of your prompt. If you open a new terminal later, go back to this folder and activate the environment again.

## Step 3: Look inside the model

```bash
python peek.py
```

The first run downloads the model, which can take a few minutes. After that, you'll see this line, followed by a grid of decimals:

```text
596,049,920 numbers
```

Those numbers are the weights. The whole model now lives on your machine.

## Step 4: Check the training examples

Open `tickets.jsonl` in any editor. Each line is one ticket with the queue a human would pick:

```json
{"text": "VPN drops every ten minutes", "queue": "network"}
```

Leave the file alone for your first run. The six samples cover three queues: `billing`, `identity`, and `network`.

## Step 5: Train

```bash
python train.py
```

Near the start, the script prints how much you're about to train:

```text
trainable params: 5,046,272 || all params: 601,096,192 || trainable%: 0.8395
```

You'll see a `loss` number every few steps, which should trend down. When the script finishes, you'll have a new `ticket-router` folder. That's your adapter, the part that knows your tickets. The original model hasn't changed.

## Step 6: Ask a question

Try a ticket the model has never seen:

```bash
python ask.py "I need a refund for last month"
```

The answer is a single queue name:

```text
billing
```

You now have a small model that reads a ticket in plain English, then tells you which queue should get the work. It runs on your own machine, with no API key and no charge per request.

### More tickets to try

None of these are in `tickets.jsonl`:

```bash
python ask.py "My authenticator app stopped sending codes"
python ask.py "The wifi in the conference room keeps cutting out"
```

Example output:

```text
identity
network
```

The training file never mentions refunds, authenticator apps, or wifi. The model connects those words to the right queue from what it already knew about language, plus your six examples.

### What to test next

Good tests go past the easy ones. Compare each answer with the queue you'd pick yourself:

| What you're testing | Try this ticket | Queue you want |
| --- | --- | --- |
| New wording | `"Why did my bill go up this month?"` | `billing` |
| New wording | `"I got a new phone and can't sign in"` | `identity` |
| New wording | `"Websites won't load from my desk"` | `network` |
| Typos | `"cant conect to the vpn"` | `network` |
| Two problems at once | `"I can't log in to download my invoice"` | You decide, then see if the model agrees |
| Something off topic | `"The coffee machine is broken"` | None of them |

Watch that last one closely. The model only knows three queues, so it will probably pick one anyway. If you need a "none of these" answer, add an `other` queue with its own examples to `tickets.jsonl`, then train again.

Six examples prove the plumbing works, but they won't make the model reliable, so expect some misses. Every miss is a good candidate for your training file.

## Step 7: Serve it as an API (optional)

Move to a Linux machine with an NVIDIA GPU. Do steps 1 and 2 there, then copy your `ticket-router` folder into the project folder. vLLM is picky about package versions, so give it an environment of its own:

```bash
python3 -m venv .venv-serve
source .venv-serve/bin/activate
pip install vllm
./serve.sh
```

Wait until the log says the server is running. From a second terminal on the same machine:

```bash
curl http://localhost:8000/v1/completions \
  -H "Content-Type: application/json" \
  -d '{"model": "ticket-router", "prompt": "Ticket: VPN is down again\nQueue:", "max_tokens": 5, "temperature": 0}'
```

The answer is in the `text` field of the response. Press Ctrl+C in the first terminal to stop the server. `serve.sh` only listens on the machine it runs on, because it sets up no login. Put real authentication in front before you open it to anyone else. If you rented the GPU, shut the machine down when you're finished.

## Step 8: Do the math

```bash
python own_or_rent.py
```

For each GPU, you'll see how many requests a month it takes before owning beats each API, along with the speed you'd need. If that speed is more than your GPU can handle, you won't break even on one.

Open the script and change the numbers at the top to match your world:

- `TOKENS_IN` and `TOKENS_OUT`: the size of a typical request
- `PEOPLE`: what the care and feeding costs you each month
- `GPU` and `API`: prices, which are list prices from December 2026

Google Cloud's line covers a machine with eight H100s, so don't compare it one to one with the others.

## Use your own data

1. Replace the lines in `tickets.jsonl` with your own examples. Start with a few hundred that a human has checked, with names, account numbers, and anything else sensitive removed.
2. Keep some examples out of the file so you can test with them later.
3. Keep queue names short. `ask.py` stops after five tokens, so raise `max_new_tokens` if longer names get cut off.
4. Delete the old `ticket-router` folder, then run steps 5 and 6 again.
5. Run your held-back examples through `ask.py` and count how many it gets right.

To try a different model, change `Qwen/Qwen3-0.6B` in `peek.py`, `train.py`, `ask.py`, and `serve.sh`. Bigger models need more memory, and their licenses vary, so read the license first.

## If something goes wrong

| What you see | Try this |
| --- | --- |
| `ModuleNotFoundError` | Activate the environment again, then rerun `pip install -r requirements.txt` |
| `ask.py` can't find `ticket-router` | Run `train.py` first, from this same folder |
| Out of memory while training | Set `per_device_train_batch_size=1` in `train.py`, then close other apps |
| Answers that aren't queue names | Add more examples before you change any settings |

## Clean up

Paste this from inside the `own-a-model-kit` folder. It deletes the Python environments, your trained `ticket-router` adapter, and the downloaded model. There's no undo, so copy `ticket-router` somewhere else first if you want to keep it. Your code and `tickets.jsonl` stay put.

**Mac or Linux:**

```bash
if [ -f train.py ] && [ -f own_or_rent.py ]; then
  deactivate 2>/dev/null
  HUB="${HF_HUB_CACHE:-${HF_HOME:-$HOME/.cache/huggingface}/hub}"
  rm -rf .venv .venv-serve ticket-router __pycache__
  rm -rf "$HUB/models--Qwen--Qwen3-0.6B" "$HUB/.locks/models--Qwen--Qwen3-0.6B"
  echo "All cleaned up."
else
  echo "Nothing deleted. Run this from inside the own-a-model-kit folder."
fi
```

**Windows**, in PowerShell:

```powershell
if ((Test-Path train.py) -and (Test-Path own_or_rent.py)) {
  if (Get-Command deactivate -ErrorAction SilentlyContinue) { deactivate }
  $hfHome = if ($env:HF_HOME) { $env:HF_HOME } else { "$HOME\.cache\huggingface" }
  $hub = if ($env:HF_HUB_CACHE) { $env:HF_HUB_CACHE } else { "$hfHome\hub" }
  $targets = ".venv", ".venv-serve", "ticket-router", "__pycache__", "$hub\models--Qwen--Qwen3-0.6B", "$hub\.locks\models--Qwen--Qwen3-0.6B"
  $targets | Where-Object { Test-Path $_ } | ForEach-Object { Remove-Item $_ -Recurse -Force }
  Write-Host "All cleaned up."
} else {
  Write-Host "Nothing deleted. Run this from inside the own-a-model-kit folder."
}
```

Want to run the kit again later? Start from the environment commands in Step 2.

**If you trained on your own tickets:** the Datasets library keeps a converted copy of them outside this folder, at `~/.cache/huggingface/datasets/json`. The script leaves that folder alone because other projects may share it. If nothing else on your machine uses it, delete it too:

```bash
rm -rf ~/.cache/huggingface/datasets/json
```

On Windows:

```powershell
Remove-Item "$HOME\.cache\huggingface\datasets\json" -Recurse -Force
```

To remove the code as well, delete the `own-a-model-kit` folder.
