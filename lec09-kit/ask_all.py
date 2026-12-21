"""第9回 宿題：questions.json の質問を open-quri の demo-api に 1 問ずつ送り、トレースを集める

使い方（open-quri のリポジトリ直下で、pnpm dev を動かしたまま別のターミナルで）:
    python3 lec09-kit/ask_all.py --label before
    python3 lec09-kit/ask_all.py --label after

- 1 問ごとに新しいスレッドで送る（前の会話が回答に影響しないように）
- 送ったあと traces.jsonl に増えた 1 行を、質問 ID を付けて results/<label>.jsonl に写す
- results/<label>.jsonl にすでにある質問は飛ばすので、途中で止めても同じコマンドで続きから送れる
- エラー（429・503 など）でトレースが増えなかったときは、待ってから送り直す
標準ライブラリだけで動く。
"""

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

KIT_DIR = Path(__file__).resolve().parent


def count_lines(path: Path) -> int:
    if not path.exists():
        return 0
    with path.open(encoding="utf-8") as f:
        return sum(1 for line in f if line.strip())


def read_line(path: Path, index: int) -> dict:
    with path.open(encoding="utf-8") as f:
        lines = [line for line in f if line.strip()]
    return json.loads(lines[index])


def send(base: str, question: str, timeout: float) -> str | None:
    """新しいスレッドで質問を送り、SSE を最後まで読む。エラーならその内容を返す"""
    body = json.dumps(
        {"message": question, "request_token": str(uuid.uuid4())}, ensure_ascii=False
    ).encode("utf-8")
    req = urllib.request.Request(
        f"{base}/v1/chat",
        data=body,
        headers={"Content-Type": "application/json", "Accept": "text/event-stream"},
        method="POST",
    )
    error = None
    try:
        with urllib.request.urlopen(req, timeout=timeout) as res:
            for raw in res:
                line = raw.decode("utf-8", "replace").strip()
                if not line.startswith("data: ") or line == "data: [DONE]":
                    continue
                try:
                    event = json.loads(line[6:])
                except json.JSONDecodeError:
                    continue
                if event.get("type") == "error":
                    error = f"{event.get('errorCode')}: {event.get('errorText')}"
    except urllib.error.HTTPError as e:
        return f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:200]}"
    except (urllib.error.URLError, TimeoutError) as e:
        return f"接続できません: {e}（pnpm dev が動いているか確かめてください）"
    return error


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    p.add_argument("--label", required=True, help="before / after など。results/<label>.jsonl に書く")
    p.add_argument("--questions", default=str(KIT_DIR / "questions.json"))
    p.add_argument("--base", default="http://localhost:8001", help="demo-api の URL")
    p.add_argument("--trace", default="apps/demo-api/data/traces.jsonl", help="demo-api のトレース")
    p.add_argument("--interval", type=float, default=35, help="質問の間に待つ秒数（Gemini 無料枠は 35 前後）")
    p.add_argument("--retries", type=int, default=3, help="失敗したときに送り直す回数")
    p.add_argument("--only", default="", help="この ID だけ送る（例: Q03,Q07）")
    p.add_argument("--timeout", type=float, default=180)
    args = p.parse_args()

    questions = json.loads(Path(args.questions).read_text(encoding="utf-8"))
    if args.only:
        wanted = {s.strip() for s in args.only.split(",")}
        questions = [q for q in questions if q["id"] in wanted]

    trace = Path(args.trace)
    out = KIT_DIR / "results" / f"{args.label}.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        done = {json.loads(line)["id"] for line in out.open(encoding="utf-8") if line.strip()}

    todo = [q for q in questions if q["id"] not in done]
    print(f"[{args.label}] 送る {len(todo)} 問（済み {len(done)} 問）→ {out}")
    failed = []
    for i, q in enumerate(todo):
        if i > 0:
            time.sleep(args.interval)
        for attempt in range(args.retries + 1):
            before = count_lines(trace)
            started = time.time()
            error = send(args.base, q["question"], args.timeout)
            # トレースはストリームの終わりに書かれるので、少し待って数え直す
            for _ in range(10):
                if count_lines(trace) > before:
                    break
                time.sleep(0.5)
            if error is None and count_lines(trace) > before:
                record = read_line(trace, before)
                record = {"id": q["id"], "label": args.label, **record}
                with out.open("a", encoding="utf-8") as f:
                    f.write(json.dumps(record, ensure_ascii=False) + "\n")
                usage = record.get("usage") or {}
                print(
                    f"  {q['id']} OK  {record.get('elapsed_s')}秒  "
                    f"入力 {usage.get('input_tokens')} / 出力 {usage.get('output_tokens')}  "
                    f"({time.time() - started:.0f}秒)"
                )
                break
            reason = error or "トレースが増えませんでした（QURI_TRACE=1 か、--trace のパスを確かめてください）"
            if attempt < args.retries:
                print(f"  {q['id']} 失敗 {reason} → 65秒待って送り直します")
                time.sleep(65)
            else:
                print(f"  {q['id']} 失敗 {reason} → あとで --only {q['id']} で送り直してください")
                failed.append(q["id"])

    print(f"[{args.label}] 完了。失敗: {', '.join(failed) if failed else 'なし'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
