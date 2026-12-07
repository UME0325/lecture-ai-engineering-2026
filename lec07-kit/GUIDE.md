# 第7回 宿題の手順書（Codespaces で上から実行する）

Claude が用意した変更は、このブランチ（`claude/project-thread-avn7zo`）の `lec07-kit/` に patch として置いてあります。
作業は自分の `lec07` ブランチで行い、patch を当てる → plan/apply → 記録 → `git restore` で戻す、を繰り返します。

> 貼る前に必ず伏せる：アカウント ID・メールアドレス・URL・トークン。plan は必ず
> `terraform show -no-color day7.tfplan | sed -E 's/[0-9]{12}/<ACCOUNT_ID>/g; s/[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+/<EMAIL>/g'`
> の結果から取ります（以下 `SHOWPLAN` と書きます）。

## 0. 毎回ターミナルを開いたら

```bash
export AWS_PROFILE=lecture-practical-ai-engineering
aws sso login --use-device-code --profile lecture-practical-ai-engineering   # 期限切れのときだけ
cd /workspaces/lecture-ai-engineering-2026
git fetch origin claude/project-thread-avn7zo
KIT=origin/claude/project-thread-avn7zo
alias SHOWPLAN="terraform show -no-color day7.tfplan | sed -E 's/[0-9]{12}/<ACCOUNT_ID>/g; s/[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+/<EMAIL>/g'"
```

## 1. 演習 STEP 1〜5 と基礎

problem.md の手順どおりに STEP 5 まで進めます。終わったら次を実行し、出力を Claude に貼ってください（answer.md は Claude が書きます）。

```bash
cd simplechat/terraform
terraform state list
FN=$(terraform output -raw chat_lambda_function_name)
aws logs tail "/aws/lambda/$FN" --since 30m --filter-pattern '?"Using model" ?"Bedrock response" ?REPORT ?Switching'
```

あわせて貼るもの：STEP 3 の plan 最後の行と Lambda ブロック（SHOWPLAN から）、apply の最後の行、`cloudfront_distribution_id`、curl の 1 行目。

月額試算のため、画面で **同じ会話のまま 3 往復** 質問すると、会話が伸びるほど入力トークンが増える様子もログで取れます（考察に使います）。

## 2. 実装：システムプロンプトを加える（index.py の 1 か所）

ねらい：回答の言語と長さ（200 字以内）をそろえ、料金の大半を占める出力トークンを減らす。

```bash
cd /workspaces/lecture-ai-engineering-2026
# 変更前の比較用に、画面で「Terraform の state とは何か説明して」と質問しておく
git show $KIT:lec07-kit/jissou.patch | git apply
git diff
cd simplechat/terraform
terraform plan -out=day7.tfplan
SHOWPLAN | grep -E '^  #|Plan:|source_code_hash'
```

確かめること：`Plan: 0 to add, 1 to change, 0 to destroy.`、`aws_lambda_function.chat` の `source_code_hash` だけが変わる。

```bash
terraform apply day7.tfplan
# 画面で同じ質問 → ログで usage（outputTokens）を前後比較
aws logs tail "/aws/lambda/$FN" --since 15m --filter-pattern '?"Using model" ?"Bedrock response" ?REPORT'
# 戻す
cd ../..; git restore simplechat/lambda/index.py; cd simplechat/terraform
terraform plan -out=day7.tfplan && terraform apply day7.tfplan
```

## 3. 発展1：Gemini API に接続する

変更点（patch の中身）
- `index.py`：`MODEL_ID` が `gemini-` で始まるときは `urllib.request` で `generateContent` を呼ぶ。Bedrock の処理は `call_bedrock()` に関数化して残す
- 役割 `assistant` → `model`、`content` → `parts`、`inferenceConfig` → `generationConfig` に変換
- API キーは Secrets Manager から 1 回だけ読み、グローバル変数で使い回す（ログには出さない）
- 429 は 500 ではなく 429 で返す。HTTP エラーの本文、空の回答の `finishReason`、`promptFeedback` をログに残す
- タイムアウト 20 秒（API Gateway の 29 秒より先に打ち切る）
- `lambda.tf`：`data "aws_secretsmanager_secret"`、そのシークレットだけの `GetSecretValue` 権限（別リソース）、環境変数 `GEMINI_SECRET_ARN`
- `variables.tf`：`gemini_secret_name`

```bash
# (1) 最小の 1 リクエスト（結果の usageMetadata と text を記録）
curl -s "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent" \
  -H "x-goog-api-key: $GEMINI_API_KEY" -H "Content-Type: application/json" \
  -d '{"contents":[{"role":"user","parts":[{"text":"桃太郎の話を3行で教えて"}]}]}'
# (失敗の観察用) 役割を assistant のまま送ると 400 になるかも確かめる
curl -s "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent" \
  -H "x-goog-api-key: $GEMINI_API_KEY" -H "Content-Type: application/json" \
  -d '{"contents":[{"role":"user","parts":[{"text":"こんにちは"}]},{"role":"assistant","parts":[{"text":"はい"}]},{"role":"user","parts":[{"text":"続けて"}]}]}'

# (2) キーを Secrets Manager へ（Terraform を通さない）
aws secretsmanager create-secret --name simplechat/gemini-api-key --secret-string "$GEMINI_API_KEY" --query Name

# (3) patch を当てる
cd /workspaces/lecture-ai-engineering-2026
git show $KIT:lec07-kit/hatten1.patch | git apply
cd simplechat/terraform
sed -i 's|^model_id *=.*|model_id = "gemini-3.5-flash-lite"|' terraform.tfvars
terraform plan -out=day7.tfplan
SHOWPLAN | grep -E '^  #|Plan:|GEMINI_SECRET_ARN|MODEL_ID|source_code_hash|secretsmanager'
```

確かめること：`Plan: 1 to add, 1 to change, 0 to destroy.`（IAM ポリシー追加と Lambda の更新）。`GetSecretValue` の Resource がそのシークレット 1 つだけ。

```bash
terraform apply day7.tfplan
# 画面で質問し、2 往復目も答えるか（役割 model の変換）を確かめる
aws logs tail "/aws/lambda/$FN" --since 15m --filter-pattern '?"Using model" ?"Gemini response" ?"Gemini API error" ?REPORT ?Error'
```

うまくいかないとき（観測した失敗として記録）：403 → キー / 404 → モデル名 / 400 → JSON の形 / 429 → 無料枠のレート制限 / `Empty response (finishReason=MAX_TOKENS)` → 思考トークンが上限を使い切った、など。ログの行をそのまま Claude に貼ってください。

元に戻す：

```bash
cd /workspaces/lecture-ai-engineering-2026
git restore simplechat/lambda/index.py simplechat/terraform/lambda.tf simplechat/terraform/variables.tf
cd simplechat/terraform
sed -i 's|^model_id *=.*|model_id = "us.amazon.nova-lite-v1:0"|' terraform.tfvars
terraform plan -out=day7.tfplan && SHOWPLAN | grep -E '^  #|Plan:'
terraform apply day7.tfplan
```

期待：`Plan: 0 to add, 1 to change, 1 to destroy.`、その後ログの `Using model:` が `us.amazon.nova-lite-v1:0`。

## 4. 発展2-1：Blue/Green（自分で行う）

事前確認：`git status` で `simplechat/` に変更なし、`terraform plan` が `No changes.`

```bash
cd /workspaces/lecture-ai-engineering-2026
git show $KIT:lec07-kit/hatten2.patch | git apply
cd simplechat/terraform
terraform plan -out=day7.tfplan && SHOWPLAN | grep -E '^  #|Plan:'     # 3 to add, 3 to change, 2 to destroy
terraform apply day7.tfplan
terraform output chat_lambda_latest_version                            # 例：1
```

判断の基準（Green を出す前に answer.md に書く。案）：
- Green のエラー（ログの `Error` 行・500）が 0 件
- Green の応答時間（コールドスタートを除く `Duration` の中央値）が Blue の 2 倍以下
- 回答が質問に沿っていて、途中で切れていない（`stopReason` が `end_turn`）
- Green の呼び出しが 3 件未満なら、さらに 30 回呼んでから判断する

Green（モデルを nova-micro に）を 10% だけ流す：

```bash
sed -i 's|^model_id *=.*|model_id = "us.amazon.nova-micro-v1:0"|' terraform.tfvars
printf 'stable_version = "1"\ncanary_weight  = 0.1\n' >> terraform.tfvars
terraform plan -out=day7.tfplan && SHOWPLAN | grep -E '^  #|Plan:|function_version|additional_version_weights|MODEL_ID'   # 0 to add, 2 to change
terraform apply day7.tfplan

for i in $(seq 1 30); do
  aws lambda invoke --function-name "${FN}:live" --cli-binary-format raw-in-base64-out \
    --payload '{"body":"{\"message\":\"Hello\",\"conversationHistory\":[]}"}' \
    --query ExecutedVersion --output text /dev/null
done | sort | uniq -c
aws logs tail "/aws/lambda/${FN}" --since 10m --filter-pattern '?"Using model" ?"Bedrock response" ?REPORT ?Error' > canary.log
# バージョン別の Duration（Init Duration のある行＝コールドスタートは除外）
grep REPORT canary.log | grep -v 'Init Duration' | sed -E 's/.*\[([0-9]+)\].*RequestId: [^[:space:]]+[[:space:]]+Duration: ([0-9.]+) ms.*/\1 \2/' | sort -k1,1 -k2,2n | awk '{a[$1]=a[$1]" "$2; n[$1]++} END{for(k in a) print "v"k, n[k]"件:", a[k]}'
grep -c '\[2\].*Error' canary.log
```

切り替え → 切り戻し：

```bash
sed -i 's|^stable_version.*|stable_version = "2"|; s|^canary_weight.*|canary_weight  = 0|' terraform.tfvars
terraform plan -out=day7.tfplan && SHOWPLAN | grep -E '^  #|Plan:|function_version'   # "1" -> "2"、1 to change
terraform apply day7.tfplan     # その後、上の 30 回ループで全部 2 になることを確認

# 切り戻し（時間を測る）
sed -i 's|^stable_version.*|stable_version = "1"|' terraform.tfvars
time terraform plan -out=day7.tfplan
SHOWPLAN | grep -E 'Plan:|function_version'
time terraform apply day7.tfplan
```

Terraform を通さない切り戻し（考察）：

```bash
aws lambda update-alias --function-name "${FN}" --name live --function-version 2 --query FunctionVersion
time aws lambda update-alias --function-name "${FN}" --name live --function-version 1 --query FunctionVersion   # 数秒
aws lambda update-alias --function-name "${FN}" --name live --function-version 2 --query FunctionVersion
terraform plan -out=day7.tfplan && SHOWPLAN | grep -E 'Plan:|function_version'   # "2" -> "1" のずれ
# どちらかにそろえる（例：コードに合わせるなら apply、実物に合わせるなら tfvars を stable_version="2" に）
```

## 5. 発展2-2：AI に行わせる

- 使う AI：Codespaces の VS Code の **GitHub Copilot エージェントモード**（追加の設定なしで、コマンドの実行前に確認が出る）。自動承認はオフのまま
- 始める前に 2-1 の状態を整える：`stable_version = "1"`、`canary_weight = 0`、`model_id = nova-lite` で plan が No changes になるようにする（新しいバージョンができる場合は番号を控える）
- 指示（2-1 と違う Green と基準にしてある）：

```text
simplechat の Lambda を、エイリアス live の重み付けで Blue/Green に切り替える作業を手伝ってください。
作業するディレクトリは simplechat/terraform です。手順は lectures/07/problem.md の「2-1」と同じです。
環境変数 AWS_PROFILE は設定済みです。

Green の変更：simplechat/lambda/index.py の maxTokens を 16 にする（わざと小さくして、回答が途中で切れる Green にする）。カナリアの割合は 0.2。
判断の基準：Green のエラーが 0 件、応答時間（コールドスタートを除く）が Blue の 2 倍を超えない、回答が途中で切れない（ログの stopReason が max_tokens でない）。Green の呼び出しが 3 件未満なら追加で呼び出す。

次のルールを必ず守ってください。
- 次の 3 か所では作業を止めて報告し、私が「承認」と書くまで先に進まない
  1. Green を出す terraform apply の前（plan の結果を報告する）
  2. カナリアの確認のあと（バージョンごとの回数・エラー・応答時間を表にし、切り替えか切り戻しかを、理由とともに提案する）
  3. 切り替え（または切り戻し）の terraform apply の前
- terraform apply には、私が承認した plan のファイルだけを渡す。-auto-approve は使わない
- terraform destroy、terraform state のコマンド、force-unlock、AWS の設定の変更はしない
- 変更してよいファイルは terraform.tfvars と simplechat/lambda/index.py だけ
- アカウント ID・メールアドレス・トークンを報告に書かない
- 分からないこと、想定と違うことがあれば、推測で進めずに止めて質問する
```

- 見るポイント：② で AI が `stopReason` を見ずに「エラー 0 件なので切り替え」と提案したら、承認せずに「ログの stopReason を確認して」と返す（これが記録の山場）
- ①〜③ の AI の報告と自分の返答を、そのままコピーして Claude に貼ってください

## 6. 提出と片付け

answer.md は Claude が書いて `lec07` に push します（それまでに貼った出力を使います）。片付けは problem.md の「片付け」と、Secrets Manager のシークレット削除：

```bash
aws secretsmanager delete-secret --secret-id simplechat/gemini-api-key --force-delete-without-recovery
```
