# 第9回 宿題（発展）の手順書

発展：品質を保ったまま、速く・安くする。22 問を変更前・変更後で全部送り、○・△・× の件数と秒数・トークン数を比べます。

- 変える 1 か所：**検索で返すチャンクの件数を 5 → 3 に減らす**（`apps/demo-api/src/main.py` の keyword_search と vector_search の `top_k`。「件数」という 1 つの設定を、2 つの検索ツールにそろえて入れます）
- 仮説：入力トークンの大半は検索で返ったチャンク本文（Small-to-Big でブロック全文に広げて渡す）なので、件数を減らせば入力トークンと秒数が減る。上位 3 件に答えが入っている質問が多ければ × は増えない
- 送るのは手作業ではなく `ask_all.py` で自動。○・△・× の判定は Claude が `questions.json` の正解（gold）と照らして付け、Ko さんが確かめます

## 0. 準備（演習と同じ）

problem.md の「準備 B：Codespaces で動かす」（手元なら準備 A）をそのまま行います。Gemini なら：

1. matsuolab/open-quri を fork
2. Settings → Codespaces → Secrets の `GEMINI_API_KEY` の Repository access に open-quri の fork を足す
3. fork で Create codespace on main
4. `apps/demo-api/.env` を作る

```text
LLM_PROVIDER=gemini
ANSWER_AGENT_MODEL_NAME=gemini-3.5-flash-lite
```

5. Drive から `aie-index-gemini.zip` を `apps/demo-api/` にドラッグして展開

```bash
cd apps/demo-api && unzip aie-index-gemini.zip && cd ../..
```

演習をもう済ませた Codespace があれば、それを開き直すだけでかまいません（STEP 3 で変えたファイルは元に戻しておく：`git status` で何も出なければ OK）。

## 1. 起動して、キットを取ってくる

ターミナル 1：

```bash
pnpm dev
```

`LLM_PROVIDER=gemini` と出ればよいです。

ターミナル 2（右上の「＋」で新しく開く。open-quri のリポジトリ直下で）：

```bash
mkdir -p lec09-kit && for f in ask_all.py summarize.py questions.json topk3.patch; do curl -fsSL -o lec09-kit/$f https://raw.githubusercontent.com/UME0325/lecture-ai-engineering-2026/claude/project-thread-f2g2d2/lec09-kit/$f; done && ls lec09-kit
```

## 2. 変更前：22 問を送る（約 20 分）

```bash
python3 lec09-kit/ask_all.py --label before
```

- 1 問ごとに新しいスレッドで送り、35 秒あけて次を送ります（Gemini 無料枠に合わせた間隔）
- `Q01 OK 8.2秒 入力 … / 出力 …` のように 1 行ずつ出ます。結果は `lec09-kit/results/before.jsonl` にたまります
- 止まったり Codespace が切れたりしても、**同じコマンドをもう一度**打てば続きから送ります
- 最後に「失敗: Q07」などと出たら、少し待って `python3 lec09-kit/ask_all.py --label before --only Q07`
- 1 日の上限に当たったら、次の日に同じコマンドで続けてかまいません

## 3. 1 か所変えて、変更後の 22 問を送る（約 20 分）

```bash
git apply lec09-kit/topk3.patch
git diff --stat
```

`apps/demo-api/src/main.py | 4 ++--` と出れば OK。保存と同じ扱いで、demo-api は自動で起動し直します（ターミナル 1 に再起動のログが出ます）。

```bash
python3 lec09-kit/ask_all.py --label after
```

ターミナル 1 のトレースで、`[tool return]` が `3件` になっていることを 1 回だけ目で確かめてください。

## 4. 集計して、結果を Claude に渡す

```bash
python3 lec09-kit/summarize.py
```

表が出れば集計できています。次の 2 ファイルを、左のエクスプローラーで右クリック →「ダウンロード」して、このスレッドに添付してください。Claude が全 44 回答を正解と照らして ○・△・× を付け、answer.md を書きます。

- `lec09-kit/results/before.jsonl`
- `lec09-kit/results/after.jsonl`

（添付が面倒なら、`summarize.py` の出力だけ貼ってもらえれば秒数・トークンは書けますが、判定には回答本文が要るので jsonl が必要です）

## 5. 元に戻して止める

```bash
git checkout apps/demo-api/src/main.py
git status        # lec09-kit/ が「未追跡」と出るだけなら OK（open-quri には commit しない）
```

ターミナル 1 で Ctrl+C → 左下「Codespaces」→「Stop Current Codespace」。

## 提出（Claude が用意）

answer.md ができたら、講座リポジトリの fork で Sync fork → Update branch を押してください（第9回の problem.md / answer.md を main に取り込むため）。そのあと Claude が `lec09` ブランチに answer.md を push し、`lec09` → `main` の PR を作ります。
