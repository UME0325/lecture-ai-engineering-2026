"""第9回 宿題：results/before.jsonl と results/after.jsonl を比べて、Markdown の表を出す

使い方:
    python3 lec09-kit/summarize.py                  # 秒数・トークン数・検索の件数を比べる
    python3 lec09-kit/summarize.py --judgments lec09-kit/judgments.json   # ○・△・× の件数も出す

judgments.json の形: {"before": {"Q01": "○", ...}, "after": {"Q01": "△", ...}}
"""

import argparse
import json
import statistics
from pathlib import Path

KIT_DIR = Path(__file__).resolve().parent


def load(path: Path) -> dict[str, dict]:
    if not path.exists():
        return {}
    records = {}
    for line in path.open(encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            records[r["id"]] = r  # 同じ ID を送り直したときは後のものを使う
    return records


def stats(r: dict) -> dict:
    usage = r.get("usage") or {}
    calls = r.get("tool_calls") or []
    return {
        "elapsed": r.get("elapsed_s") or 0.0,
        "input": usage.get("input_tokens") or 0,
        "output": usage.get("output_tokens") or 0,
        "calls": len(calls),
        "chunks": sum(len(c.get("results") or []) for c in calls),
        "chars": r.get("answer_chars") or 0,
        "type": (r.get("answer_basis") or {}).get("answer_type") or "undeclared",
    }


def pct(before: float, after: float) -> str:
    if not before:
        return "-"
    return f"{(after - before) / before * 100:+.1f}%"


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--before", default=str(KIT_DIR / "results" / "before.jsonl"))
    p.add_argument("--after", default=str(KIT_DIR / "results" / "after.jsonl"))
    p.add_argument("--judgments", default="")
    args = p.parse_args()

    before, after = load(Path(args.before)), load(Path(args.after))
    ids = sorted(set(before) & set(after))
    judg = json.loads(Path(args.judgments).read_text(encoding="utf-8")) if args.judgments else {}

    def version(records: dict) -> str:
        vs = {(r["versions"].get("model"), r["versions"].get("system_prompt_sha256")) for r in records.values()}
        return ", ".join(f"model={m} prompt={h}" for m, h in sorted(vs, key=str))

    print(f"- 変更前: {len(before)} 問（{version(before)}）")
    print(f"- 変更後: {len(after)} 問（{version(after)}）")
    print(f"- 両方そろった質問: {len(ids)} 問\n")

    if not ids:
        return
    b = [stats(before[i]) for i in ids]
    a = [stats(after[i]) for i in ids]

    print("| 指標（両方そろった質問の合計） | 変更前 | 変更後 | 差 |")
    print("|---|---:|---:|---:|")
    for key, name, fmt in [
        ("elapsed", "秒数", "{:.1f}"),
        ("input", "入力トークン", "{:,}"),
        ("output", "出力トークン", "{:,}"),
        ("calls", "検索の呼び出し回数", "{:,}"),
        ("chunks", "返ったチャンク数", "{:,}"),
        ("chars", "回答の字数", "{:,}"),
    ]:
        sb, sa = sum(x[key] for x in b), sum(x[key] for x in a)
        print(f"| {name} | {fmt.format(sb)} | {fmt.format(sa)} | {pct(sb, sa)} |")
    med_b = statistics.median(x["elapsed"] for x in b)
    med_a = statistics.median(x["elapsed"] for x in a)
    print(f"| 秒数の中央値 | {med_b:.1f} | {med_a:.1f} | {pct(med_b, med_a)} |")

    if judg:
        print("\n| 判定 | 変更前 | 変更後 |")
        print("|---|---:|---:|")
        for mark in ["○", "△", "×"]:
            nb = sum(1 for i in ids if judg.get("before", {}).get(i) == mark)
            na = sum(1 for i in ids if judg.get("after", {}).get(i) == mark)
            print(f"| {mark} | {nb} | {na} |")

    print("\n| # | 判定 前→後 | 秒数 前→後 | 入力トークン 前→後 | 出力トークン 前→後 | チャンク 前→後 | answer_type 前→後 |")
    print("|---|---|---|---|---|---|---|")
    for i, x, y in zip(ids, b, a, strict=True):
        jb = judg.get("before", {}).get(i, "")
        ja = judg.get("after", {}).get(i, "")
        print(
            f"| {i} | {jb}→{ja} | {x['elapsed']:.1f}→{y['elapsed']:.1f} | {x['input']:,}→{y['input']:,} | "
            f"{x['output']:,}→{y['output']:,} | {x['chunks']}→{y['chunks']} | {x['type']}→{y['type']} |"
        )


if __name__ == "__main__":
    main()
