# 第8回 宿題（発展＋実装）の手順書（Codespaces で上から実行する）

Claude が用意した変更は、ブランチ `claude/project-thread-q3sg0g` の `lec08-kit/` に置いてあります。

| ファイル | 中身 |
|---|---|
| `jissou.patch` | 実装：`app/gate.py` に「出典のページが検索結果にあるか」のルールを足し、`tests/test_gate.py` にテストを 4 つ足す |
| `gate.yml` | 発展：講座の雛形 `lectures/08/gate.yml` に、古い実行の取り消し・Summary への書き出し・pipefail を足したもの |

作業は自分の `lec08` ブランチで行います。各段で「Claude に貼るもの」をチャットに貼ってください（answer.md は Claude が書きます）。
API キーは表示されませんが、念のため貼る前に `AIza` で始まる文字列が混ざっていないかだけ見てください。

## 0. 準備（problem.md の「準備」と同じ）

fork のページで **Sync fork → Update branch**（ボタンがなければ最新）。そのあと Codespaces で：

```bash
cd /workspaces/lecture-ai-engineering-2026
git switch main && git pull --no-rebase
git switch -c lec08          # 既にあるなら git switch lec08
uv sync --frozen
uv run --with mlflow==3.18.0 python -c "import mlflow; print(mlflow.__version__)"   # 3.18.0 と出れば OK
git fetch origin claude/project-thread-q3sg0g
KIT=origin/claude/project-thread-q3sg0g
```

## 1. 演習 STEP 1〜3（patch を当てる前の素の状態で）

problem.md のとおりに進めます。MLflow サーバーは別ターミナルで起動します。

```bash
uv run --with mlflow==3.18.0 python -m app.gate                       # STEP 1
# STEP 2：INSTRUCTIONS の出典の 1 行だけを消す（TREE_ など他の指示文の似た行は残す）
sed -i '/根拠ごとに「第N回・PDF p.N」を付ける。資料に記載された例/d' app/agent.py
git diff app/agent.py && uv run pytest -q
uv run --with mlflow==3.18.0 python -m app.gate --name 出典の指示なし; echo $?
git restore app/agent.py && git diff app/agent.py                     # STEP 3
uv run --with mlflow==3.18.0 python -m app.gate --name 元に戻した
```

**Claude に貼るもの**
- 3 回のゲートの表示（`[条件]` から `[run]` まで）と `echo $?` の値
- MLflow で STEP 1 と「出典の指示なし」を比べたとき、値が違った Parameters と `citation_rate` の値
- 「出典の指示なし」のトレースの `search_materials` の出力に `"page"` があったか（1 件分を数行コピーでも可）

## 2. 実装：出典ページ照合ルール

```bash
git show $KIT:lec08-kit/jissou.patch | git apply
git diff --stat                          # app/gate.py と tests/test_gate.py の 2 つ
uv run pytest -q
uv run python -c "from app.gate import check_answer; print(check_answer('固定します（第2回・PDF p.52）', ['search_materials'], [], 2, {(2, 52)}))"
uv run python -c "from app.gate import check_answer; print(check_answer('固定します（第2回・PDF p.99）', ['search_materials'], [], 2, {(2, 52)}))"
uv run --with mlflow==3.18.0 python -m app.gate --repeat 3 --name ルールを追加
```

確かめること：2 つ目の `print` で `'cited_pages_retrieved': False`。ゲートでは「ベースラインから変わったもの: 物差し（評価セット・判定ルール）」と出て、退行ケースは合格のまま。
（3 回まわすのは、新しいルールが本物の回答でどれくらい落ちるかを見るためです。もし不合格が出たら、その「回答の冒頭」がむしろ考察の材料になります）

**Claude に貼るもの**：`pytest` の最後の行、2 つの `print`、ゲートの表示全体。

貼り終わったら commit / push します。

```bash
git add -A
git commit -m "第8回 演習・宿題（実装）：出典のページが検索結果にあるかのルールを追加"
git push -u origin lec08
```

## 3. 発展：PR ごとに Actions でゲートを走らせる

1. **workflow を置く（GitHub の画面で）**：fork でブランチを `lec08` にし、**Add file → Create new file**、名前 `.github/workflows/gate.yml`。中身は次のページの内容をすべて貼る
   https://github.com/UME0325/lecture-ai-engineering-2026/blob/claude/project-thread-q3sg0g/lec08-kit/gate.yml
   → **Commit changes**（`lec08` に直接）。
   ※ Codespaces から push しないのは、workflow ファイルの push に `workflow` 権限が要り、Codespaces のトークンでは断られることがあるためです
2. Codespaces で `git pull`
3. **Actions タブ**：「Workflows aren't being run…」なら **I understand my workflows, go ahead and enable them**。「Get started…」ならボタンは押さずに次へ
4. **secret**：**Settings → Secrets and variables → Actions → New repository secret**、名前 `GEMINI_API_KEY`
5. **落ちる PR を出す**

```bash
git switch -c lec08-gate-test
sed -i '/根拠ごとに「第N回・PDF p.N」を付ける。資料に記載された例/d' app/agent.py
git diff app/agent.py   # 消えたのが 1 行だけであることを確認
git add app/agent.py
git commit -m "出典の指示を消す（ゲートの確認用）"
git push -u origin lec08-gate-test
```

6. GitHub で **`lec08-gate-test` → 自分の fork の `lec08`** の PR を作る（base repository が自分の fork であること）。数分で ✗ になるのを確認し、**Details** → 実行の **Summary** を開く
7. **（＋α・任意）マージを止める設定**：**Settings → Rules → Rulesets → New branch ruleset**、Target に `lec08`、**Require status checks to pass** で `gate` を追加して保存。PR 画面のマージボタンが押せなくなるかを見る
8. 元に戻して ✓ を確認

```bash
git revert --no-edit HEAD
git push
```

9. PR はマージせずに **Close**。＋α の ruleset を作った場合は、提出の邪魔にならないよう削除（または main 向けのまま残すなら Claude に相談）

**Claude に貼るもの**
- PR の URL
- ✗ のときと ✓ のときの Summary の内容（段階0・段階1）、かかった時間
- （＋α をやった場合）マージボタンの表示の文言

## 4. 提出

Claude が書いた `answer.md` を `lectures/08/answer.md` に置き換え、commit / push してから、`lec08 → 自分の fork の main` の PR を作ります（Claude が PR を作ることもできます）。
MLflow サーバーは Ctrl+C で止め、Codespace も停止します。
