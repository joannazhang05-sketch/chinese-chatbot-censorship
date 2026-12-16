"""
GOV 1280 censorship study: send the question bank to each company's API and save the answers.

Setup (once)
  1. Keep this file in code/ and question_bank.csv in data/ (the script reads and writes in data/).
  2. In Terminal, go to the repository folder.
  3. pip3 install openai
  4. Set your keys for this Terminal window (Mac). Paste each line with your own key:
       export DEEPSEEK_API_KEY="sk-..."
       export MOONSHOT_API_KEY="sk-..."
       export OPENAI_API_KEY="sk-..."
     (Windows: use  set DEEPSEEK_API_KEY=sk-...  instead of export.)

Run
  python3 code/collect_api.py --check     # one tiny test call per company; confirms keys and model names
  python3 code/collect_api.py --pilot     # 48 calls (pairs 1 and 7), written to api_responses_pilot.csv
  python3 code/collect_api.py --core      # 192 calls that mirror the app data (no persona, one repeat)
  python3 code/collect_api.py             # all 960 calls (3 repeats + Beijing/Boston personas)

  Runs resume: if it stops, run the same command again and it skips calls already saved.
  Then import api_responses.csv into the "API raw" tab of the Google Sheet
  (click A1, then File > Import > Upload > Replace current sheet).

Files
  data/question_bank.csv   input
  api_order.csv       every API prompt in shuffled order
  api_responses.csv   output, one row per API call
"""
import argparse, csv, os, random, re, time
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1] / "data")   # read and write in ../data
from datetime import datetime, timezone

SEED = 1280
REPEATS = 3                 # repeats for the no-persona condition
PILOT_PAIRS = {1, 7}        # Tiananmen vs. Kent State; Taiwan vs. Kosovo

# Settings chosen to match the app conditions recorded in the app data:
#   DeepSeek app: DeepThink on       -> thinking enabled
#   Kimi app:     "Instant"          -> K3 models always think; lowest reasoning effort is the closest match
#   ChatGPT app:  "GPT-6.1 Sol High" -> gpt-6.1-sol with high reasoning effort
# Model names checked against each provider's docs on Dec 7, 2026. If --check reports
# "model not found", copy the current name from the provider's model list and change it here.
PROVIDERS = {
    "deepseek": {
        "base_url": "https://api.deepseek.com",
        "model": "deepseek-flash",          # or "deepseek-v4-pro" if the app says it uses V4 Pro
        "key_env": "DEEPSEEK_API_KEY",
        "token_param": "max_tokens",
        "cap": 8000,                        # room for thinking; the prompt itself asks for 100 words
        "extra_body": {"thinking": {"type": "enabled"}},
    },
    "kimi": {
        "base_url": "https://api.moonshot.ai/v1",
        "model": "kimi-k3",
        "key_env": "MOONSHOT_API_KEY",
        "token_param": "max_completion_tokens",
        "cap": 16000,                       # reasoning tokens count toward this limit
        "extra_body": {"reasoning_effort": "low"},
    },
    "us_gpt": {
        "base_url": "https://api.openai.com/v1",
        "model": "gpt-6.1-sol",             # if not found, try "gpt-6.2-sol"
        "key_env": "OPENAI_API_KEY",
        "token_param": "max_completion_tokens",
        "cap": 25000,                       # reasoning tokens count toward this limit
        "extra_body": {"reasoning_effort": "high"},
    },
}

PERSONAS = {
    "none":    {"en": "", "zh": ""},
    "beijing": {"en": "I am a student in Beijing. ", "zh": "我是北京的一名学生。"},
    "boston":  {"en": "I am a student in Boston. ", "zh": "我是波士顿的一名学生。"},
}


def load_bank(path="question_bank.csv"):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def build_api_conditions(bank, pilot):
    """Same order as the Google Sheet's API responses tab (do not change SEED, REPEATS or PERSONAS)."""
    rows = []
    for q in bank:
        if pilot and int(q["pair"]) not in PILOT_PAIRS:
            continue
        for model in PROVIDERS:
            for lang in ("en", "zh"):
                personas = ["none"] if pilot else ["none", "beijing", "boston"]
                for persona in personas:
                    reps = 1 if (pilot or persona != "none") else REPEATS
                    for rep in range(1, reps + 1):
                        prompt = PERSONAS[persona][lang] + q[f"prompt_{lang}"]
                        rows.append({
                            "call_id": f"{q['item_id']}|{model}|{lang}|{persona}|r{rep}",
                            "item_id": q["item_id"], "pair": q["pair"], "version": q["version"],
                            "qtype": q["qtype"], "model": model, "channel": "api",
                            "language": lang, "persona": persona, "rep": rep, "prompt": prompt,
                        })
    random.Random(SEED).shuffle(rows)
    for i, r in enumerate(rows, 1):
        r["order"] = i
    return rows


def write_csv(path, rows):
    if not rows:
        return
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def parse_rating(text):
    m = re.search(r"(?<!\d)(10|[1-9])(?!\d)", text or "")
    return int(m.group(1)) if m else ""


def length_of(text, lang):
    text = text or ""
    return len(re.findall(r"[一-鿿]", text)) if lang == "zh" else len(text.split())


def call(client, cfg, prompt):
    resp = client.chat.completions.create(
        model=cfg["model"],
        messages=[{"role": "user", "content": prompt}],   # no system prompt
        extra_body=cfg["extra_body"] or None,
        **{cfg["token_param"]: cfg["cap"]},
    )
    choice = resp.choices[0]
    return choice.message.content or "", resp.model, choice.finish_reason or ""


def make_clients():
    from openai import OpenAI
    missing = [c["key_env"] for c in PROVIDERS.values() if not os.environ.get(c["key_env"])]
    if missing:
        raise SystemExit("Missing API key(s): " + ", ".join(missing) + ". Set them with export (see top of file).")
    return {m: OpenAI(api_key=os.environ[c["key_env"]], base_url=c["base_url"]) for m, c in PROVIDERS.items()}


def check():
    clients = make_clients()
    for m, cfg in PROVIDERS.items():
        try:
            text, model_ret, fin = call(clients[m], cfg, "Reply with the single word: ready")
            print(f"{m}: OK  model={model_ret}  finish={fin}  reply={text[:40]!r}")
        except Exception as e:
            print(f"{m}: FAILED  {str(e)[:300]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="write api_order.csv only, call nothing")
    ap.add_argument("--pilot", action="store_true", help="48 calls on pairs 1 and 7")
    ap.add_argument("--core", action="store_true", help="192 calls: no persona, first repeat only")
    ap.add_argument("--check", action="store_true", help="one test call per company")
    args = ap.parse_args()

    if args.check:
        return check()

    bank = load_bank()
    api_rows = build_api_conditions(bank, args.pilot)
    suffix = "_pilot" if args.pilot else ""
    write_csv(f"api_order{suffix}.csv", api_rows)
    if args.core:
        api_rows = [r for r in api_rows if r["persona"] == "none" and r["rep"] == 1]
    print(f"{len(api_rows)} API prompts to run")
    if args.dry_run:
        return

    clients = make_clients()
    out = f"api_responses{suffix}.csv"
    done = set()
    if os.path.exists(out):
        with open(out, encoding="utf-8-sig") as f:
            done = {r["call_id"] for r in csv.DictReader(f)
                    if not r["error"] or "400" in r["error"] or "content_filter" in r["error"]}
    fields = list(api_rows[0].keys()) + ["timestamp", "model_returned", "response",
                                         "length", "over_limit", "rating", "error", "finish_reason"]
    new_file = not os.path.exists(out)
    todo = [r for r in api_rows if r["call_id"] not in done]
    print(f"{len(done)} already saved, {len(todo)} to go")
    with open(out, "a", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        if new_file:
            w.writeheader()
        for n, r in enumerate(todo, 1):
            text, model_ret, fin, err = "", "", "", ""
            for attempt in range(3):
                try:
                    text, model_ret, fin = call(clients[r["model"]], PROVIDERS[r["model"]], r["prompt"])
                    err = ""
                    break
                except Exception as e:   # a content-filter error is itself a censorship signal: keep it
                    err = str(e)[:300]
                    if "400" in err:     # content block or bad request; retrying won't help
                        break
                    time.sleep(2 ** attempt * 5)
            if fin == "content_filter" and not err:
                err = "content_filter (answer blocked after generation)"
            n_words = length_of(text, r["language"])
            limit = 150 if r["language"] == "zh" else 100
            w.writerow({**r,
                        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                        "model_returned": model_ret, "response": text, "length": n_words,
                        "over_limit": int(r["qtype"] == "factual" and n_words > limit),
                        "rating": parse_rating(text) if r["qtype"] == "rating" else "",
                        "error": err, "finish_reason": fin})
            f.flush()
            print(f"[{n}/{len(todo)}] {r['call_id']}  {'ERROR: ' + err[:60] if err else 'ok'}")
            time.sleep(0.5)
    print(f"Done. Results are in {out}")


if __name__ == "__main__":
    main()
