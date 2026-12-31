"""Remove what this kit put on your machine. Shows you the list and asks first."""
import argparse
import json
import os
import shutil
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent
MODEL = "models--Qwen--Qwen3-0.6B"


def cache_folders():
    """Find the Hugging Face caches, including any custom locations."""
    home = Path(os.environ.get("HF_HOME") or Path.home() / ".cache" / "huggingface").expanduser()
    hub = Path(os.environ.get("HF_HUB_CACHE") or home / "hub").expanduser()
    datasets = Path(os.environ.get("HF_DATASETS_CACHE") or home / "datasets").expanduser()
    return hub, datasets


def ticket_copies(datasets):
    """Find cached copies of the training tickets by their two columns: text and queue."""
    for info in (datasets / "json").glob("*/*/*/dataset_info.json"):
        try:
            columns = json.loads(info.read_text(encoding="utf-8")).get("features") or {}
        except (OSError, ValueError):
            continue
        if set(columns) == {"text", "queue"}:
            yield info.parents[2]


def size(path):
    files = (f for f in path.rglob("*") if f.is_file() and not f.is_symlink())
    return sum(f.stat().st_size for f in files)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--keep-adapter", action="store_true", help="keep your trained ticket-router folder")
    parser.add_argument("--keep-model", action="store_true", help="keep the downloaded Qwen model")
    parser.add_argument("--dry-run", action="store_true", help="show the list, delete nothing")
    parser.add_argument("--yes", action="store_true", help="skip the question")
    args = parser.parse_args()

    hub, datasets = cache_folders()
    targets = [KIT / ".venv", KIT / ".venv-serve", KIT / "__pycache__"]
    if not args.keep_adapter:
        targets.append(KIT / "ticket-router")
    if not args.keep_model:
        targets += [hub / MODEL, hub / ".locks" / MODEL]
    targets += sorted(set(ticket_copies(datasets)))
    targets = [t for t in targets if t.is_dir() and not t.is_symlink()]

    if not targets:
        print("Nothing left to delete.")
        return

    print("This will delete:\n")
    for target in targets:
        print(f"  {size(target) / 1_000_000:>8,.1f} MB  {target}")
    print("\nYour code and tickets.jsonl stay put.")

    if args.dry_run:
        print("Dry run, nothing deleted.")
        return

    # Windows can't delete a Python that's still running.
    if os.name == "nt" and KIT in Path(sys.prefix).resolve().parents:
        sys.exit("\nNothing deleted. Run 'deactivate' first, then: py -3.13 cleanup.py")

    if not args.yes:
        try:
            answer = input("\nThere's no undo. Delete these folders? [y/N] ")
        except EOFError:
            answer = ""
        if answer.strip().lower() not in ("y", "yes"):
            print("Nothing deleted.")
            return

    failed = False
    for target in targets:
        try:
            shutil.rmtree(target)
        except OSError as error:
            failed = True
            print(f"Couldn't delete {target}: {error}")
    if failed:
        sys.exit("Some folders wouldn't delete. Close anything using them, then try again.")
    print("Cleanup finished. If your prompt still shows (.venv), run: deactivate")


if __name__ == "__main__":
    main()
