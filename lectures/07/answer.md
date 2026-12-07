# 第7回 解答

## 演習

<!-- アカウント ID・メールアドレス・トークン・パスワード・画面の URL は書かないでください。`aws sts get-caller-identity` の `Arn` にはメールアドレスが含まれるので貼りません。plan は、problem.md の STEP 3 の手順 5 のコマンド（`terraform show -no-color day7.tfplan | sed ...`）の結果から貼ります。終わらなかった STEP は、空欄のままでかまいません。 -->

- STEP 3 の plan の最後の行：`Plan: 36 to add, 0 to change, 0 to destroy.`
  - 作成（add）だけで、削除・置き換えはなし。`aws_cloudfront_distribution.website`、`aws_cognito_user_pool.chatbot`、`aws_cognito_user.allowed[0]`、`aws_lambda_function.chat` が作られることを確認した
  - `aws_iam_role_policy.chat_lambda_bedrock` で許可される操作は `bedrock:InvokeModel`、`bedrock:InvokeModelWithResponseStream`、`sts:AssumeRole`（共有の Bedrock のロール）だけだった
- STEP 3 の plan のうち、`aws_lambda_function.chat` のブロック（`# aws_lambda_function.chat will be created` の行から、対応する `}` まで）：

```text
  # aws_lambda_function.chat will be created
  + resource "aws_lambda_function" "chat" {
      + architectures                  = (known after apply)
      + arn                            = (known after apply)
      + code_sha256                    = (known after apply)
      + filename                       = "./.build/chat_lambda.zip"
      + function_name                  = "simplechat-chat"
      + handler                        = "index.lambda_handler"
      + id                             = (known after apply)
      + invoke_arn                     = (known after apply)
      + last_modified                  = (known after apply)
      + memory_size                    = 128
      + package_type                   = "Zip"
      + publish                        = false
      + qualified_arn                  = (known after apply)
      + qualified_invoke_arn           = (known after apply)
      + region                         = "us-east-1"
      + reserved_concurrent_executions = -1
      + response_streaming_invoke_arn  = (known after apply)
      + role                           = (known after apply)
      + runtime                        = "python3.14"
      + signing_job_arn                = (known after apply)
      + signing_profile_version_arn    = (known after apply)
      + skip_destroy                   = false
      + source_code_hash               = "97za2F2JQ5p2DkQFhVZZKgsRebHPG5rElraaqnXIPoM="
      + source_code_size               = (known after apply)
      + tags_all                       = {
          + "Environment" = "Dev"
          + "ManagedBy"   = "Terraform"
          + "Project"     = "simplechat"
        }
      + timeout                        = 30
      + version                        = (known after apply)

      + environment {
          + variables = {
              + "MODEL_ID"                = "us.amazon.nova-lite-v1:0"
              + "SHARED_BEDROCK_ROLE_ARN" = "arn:aws:iam::<ACCOUNT_ID>:role/simplechat-shared-bedrock"
            }
        }

      + ephemeral_storage (known after apply)

      + logging_config (known after apply)

      + tracing_config (known after apply)
    }
```

- STEP 4 の apply の最後の行：画面の最後の行は警告の枠（`╵`）だったため、apply のあとに確かめた。`terraform state list` はリソース 36 件＋data 8 件の 44 件、`terraform plan` は `No changes. Your infrastructure matches the configuration.` で、plan の 36 件がすべて作られている
- STEP 4 の `cloudfront_distribution_id`：`E19P918BXHBES4`
- STEP 5 のログイン前の API の結果（`curl` の 1 行目）：`401`（API Gateway の Cognito オーソライザーが返すため、Lambda は呼ばれずログにも出ない）
- STEP 5 の Lambda のログ（STEP 5 の手順 7 のコマンドで表示された行。回答の本文は途中を略、共有ロールのアカウント ID は伏せた）：

```text
2026-12-07T02:51:05.528000+00:00 2026/12/07/[$LATEST]10e79f9121794502988af123a62b49a6 Using model: us.amazon.nova-lite-v1:0
2026-12-07T02:51:08.194000+00:00 2026/12/07/[$LATEST]10e79f9121794502988af123a62b49a6 Switching to the shared Bedrock role (temporary, for lecture 7): arn:aws:iam::<ACCOUNT_ID>:role/simplechat-shared-bedrock
2026-12-07T02:51:12.769000+00:00 2026/12/07/[$LATEST]10e79f9121794502988af123a62b49a6 Bedrock response: {"output": {"message": {"content": [{"text": "Terraform は Infrastructure as Code (IaC) ツールであり、…（略）…これは"}], "role": "assistant"}}, "stopReason": "max_tokens", "usage": {"inputTokens": 10, "outputTokens": 512, "totalTokens": 522, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
2026-12-07T02:51:12.788000+00:00 2026/12/07/[$LATEST]10e79f9121794502988af123a62b49a6 REPORT RequestId: c4380161-6560-4e76-970a-f040fabe88c0  Duration: 9195.08 ms    Billed Duration: 9646 ms      Memory Size: 128 MB     Max Memory Used: 92 MB  Init Duration: 450.19 ms
2026-12-07T02:51:27.540000+00:00 2026/12/07/[$LATEST]10e79f9121794502988af123a62b49a6 Using model: us.amazon.nova-lite-v1:0
2026-12-07T02:51:30.648000+00:00 2026/12/07/[$LATEST]10e79f9121794502988af123a62b49a6 Bedrock response: {"output": {"message": {"content": [{"text": "Terraform の状態ファイルを Amazon S3 などのクラウドストレージサービスに保存する主な理由は、…（略）…backend"}], "role": "assistant"}}, "stopReason": "max_tokens", "usage": {"inputTokens": 538, "outputTokens": 512, "totalTokens": 1050, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
2026-12-07T02:51:30.650000+00:00 2026/12/07/[$LATEST]10e79f9121794502988af123a62b49a6 REPORT RequestId: a64ff5df-5ace-48a8-8403-60619991ebd6  Duration: 3111.06 ms    Billed Duration: 3112 ms      Memory Size: 128 MB     Max Memory Used: 92 MB
```

- 気づき・疑問：
  - 自分のアカウントでは Bedrock の 1 日のトークン枠が 0（`ThrottlingException: Too many tokens per day`）で、Lambda は 1 回目の呼び出しで共有の Bedrock に切り替えた（`Switching to …` の行）。「Using model」から切り替えまで約 2.7 秒かかっており、1 回目の 9.2 秒のうち、コールドスタート（Init 0.45 秒）より、自分のアカウントでの失敗と再試行の待ち時間のほうが大きい。2 回目は切り替え済みのため 3.1 秒だった
  - 2 回とも `stopReason` が `max_tokens` で、回答が 512 トークンちょうどで途中で切れていた（画面でも文の途中で終わっている）。エラーにはならないので、HTTP の状態コードやエラー件数だけを見ていると気づけない。実装ではここを直す
  - 2 回目の入力は 10 → 538 トークンに増えた。画面が会話の履歴（前の回答 512 トークンを含む）をそのまま送り直すためで、会話を続けるほど入力が積み上がる

## 宿題

<!-- 基礎・実装・発展1・発展2の順に進め、できたところまで書いて提出します。 -->

- どこまで進んだか：発展2（基礎・実装・発展1・発展2 のすべて）
- やったこと：Terraform で simplechat を自分の AWS アカウントにデプロイし、plan の内容（作成のみ・権限・Lambda の設定）を確かめてから apply した（基礎）。ログで見つけた「回答が `max_tokens` で切れる」問題を、システムプロンプトで直した（実装）。LLM の接続先を Gemini API に変え、キーを Secrets Manager で渡した（発展1）。Lambda のバージョンとエイリアスで Blue/Green を組み、カナリア → 切り替え → 切り戻し → Terraform を通さない切り戻しとずれの確認を自分で行い、同じ作業を GitHub Copilot のエージェントに行わせて承認した（発展2）
- 基礎の記録（動作・公開範囲・構成・月額試算。実装・発展1・発展2 は下の欄に書きます）：

**動作**

| 時刻（UTC） | モデル | 入力 / 出力トークン | stopReason | 実行時間 |
|---|---|---|---|---|
| 02:51:05〜12 | us.amazon.nova-lite-v1:0（共有の Bedrock に切り替え） | 10 / 512 | max_tokens | 9,195 ms（Init 450 ms を含むコールドスタート） |
| 02:51:27〜30 | us.amazon.nova-lite-v1:0（共有の Bedrock） | 538 / 512 | max_tokens | 3,111 ms |

メモリは 128 MB 中 92 MB を使用。

**公開範囲**

- 画面の URL（CloudFront）：URL を知っていれば誰でも画面（HTML・JS）は読み込める。ただし画面にあるのはログインの画面だけで、チャットは使えない
- サインアップ：Cognito の `allow_admin_create_user_only = true` で、画面からのアカウント作成はできない（Create Account のタブもない）。ログインできるのは `allowed_emails` に書いたアドレス（自分 1 件）だけ
- API：`POST /chat` は Cognito のトークンがないと API Gateway が 401 を返す（`curl` で確認）。Lambda まで届かないので、ログイン前に Bedrock の料金が発生することはない。CORS のプリフライト（OPTIONS）だけは認証なし
- ログインしないとできないこと：質問を送り、回答を受け取ること（＝ Bedrock を呼ぶこと）すべて

**構成**（`terraform state list` から、役割ごとに対応するリソース）

| 役割 | リソース |
|---|---|
| 画面の配信（CDN） | `aws_cloudfront_distribution.website`、`aws_cloudfront_origin_access_control` |
| 画面ファイルの保存 | `aws_s3_bucket.website`（一般公開を禁止し、CloudFront からだけ読める）、`aws_s3_bucket_public_access_block.website`、`aws_s3_bucket_policy.website`、`aws_s3_object.frontend` / `index_html` / `config_js`（画面ファイルと設定） |
| 利用者の認証 | `aws_cognito_user_pool.chatbot`、`aws_cognito_user_pool_client.chatbot`、`aws_cognito_user.allowed[0]` |
| API の入口 | `aws_api_gateway_rest_api.chatbot`、`aws_api_gateway_authorizer.cognito`、`aws_api_gateway_method` / `integration`、`aws_api_gateway_deployment`、`aws_api_gateway_stage.prod` |
| アプリの処理 | `aws_lambda_function.chat`、`aws_iam_role.chat_lambda`、`aws_lambda_permission.api_gateway` |
| 回答の生成 | `aws_iam_role_policy.chat_lambda_bedrock`（Bedrock を呼ぶ権限）、環境変数 `MODEL_ID` |
| ログ | `aws_cloudwatch_log_group.chat_lambda`（保持 7 日） |

**月額試算**（推論）

- 前提：利用者 100 人 × 1 日 10 回 × 20 日 = 月 20,000 回。会話は平均 2 往復とし、ログの値から 1 回あたり入力 (10 + 538) / 2 = 274 トークン、出力 512 トークン
- 単価（Amazon Nova Lite、オンデマンド）：入力 0.06 ドル / 100 万トークン、出力 0.24 ドル / 100 万トークン
- 入力：20,000 × 274 = 548 万トークン × 0.06 / 100 万 ≒ 0.33 ドル
- 出力：20,000 × 512 = 1,024 万トークン × 0.24 / 100 万 ≒ 2.46 ドル
- **推論の月額 ≒ 2.79 ドル（約 420 円、1 ドル 150 円）**。出力が約 88% を占める
- そのほか（無料利用枠を引く前）：Lambda 約 0.13 ドル（0.125 GB × 平均 3.1 秒 × 20,000 回 ＋ リクエスト）、API Gateway（REST）約 0.07 ドル（100 万件あたり 3.5 ドル）、CloudWatch Logs 約 0.04 ドル（1 回 約 4 KB × 20,000）、CloudFront 約 0.05 ドル、Cognito 約 1.5 ドル（100 MAU × 0.015 ドル。1 万 MAU までは無料枠）、S3 はほぼ 0。合計で月 4〜5 ドル程度
- 考察：出力 512 トークンは上限に張り付いた値（`max_tokens`）で、本来はもっと短くてよい回答まで上限まで書いている。また会話を n 往復続けると、毎回それまでの履歴を送り直すので、入力の合計は n² に比例して増える（Lambda は履歴を 20 件で打ち切る）

- AI ツールを使った箇所と、自分で確かめた範囲：
  - Claude（Claude Code）：手順の案内、実装・発展1・発展2 の変更（patch。Gemini を呼ぶ `index.py`、Secrets Manager の Terraform、エイリアスの Terraform）、plan で確かめる項目の整理、ログの集計コマンド、answer.md の下書き、月額試算の計算。Gemini を呼ぶコードは、API を模したテスト（正常・429・400・空の回答）で確かめてから使った
  - GitHub Copilot（エージェント）：発展2-2 の作業そのもの（上の記録のとおり）
  - 自分で行い、確かめたこと：AWS へのログイン、すべての plan・apply の実行（2-2 を除く）、各 plan の件数と変わるリソース、画面でのログインと質問、`curl` の 401、Lambda のログ（`usage`・`stopReason`・`Duration`）、Gemini への `curl` と失敗の観察、カナリアの呼び出しと集計、切り戻しの時間、2-2 の後のエイリアスの状態とコードの戻し
- 気づき・疑問：
  - いちばんの気づきは、「エラーにならない失敗」が何度も出たこと。基礎の `max_tokens`（回答が切れても 200）、Gemini に役割 `assistant` を送っても 200、2-2 の Green（エラー 0 件で応答時間はむしろ速い）。HTTP の状態コードやエラー件数だけでは気づけず、ログの `stopReason` / `finishReason` を見て、はじめて分かった。判断の基準に「回答の中身が正常か」を入れておくことが大事だと分かった
  - plan は「何がどこで変わるか」を事前に見られるが、「その変更で何が起きるか」までは教えてくれない。エイリアス化の plan は正しかったが、許可の置き換え（消してから作る）の間に 500 が出た。「must be replaced」の行は、利用者から見て止まる時間があるかどうかも考えて読む必要がある
  - 疑問：共有の Bedrock への切り替えを、実行環境の中の変数でしか覚えていないので、新しい実行環境（新しいバージョン・コールドスタート）ごとに約 2.7 秒の失敗と再試行が起きていた。本番で「片方が使えないときに別のほうへ切り替える」仕組みを作るなら、切り替えの状態をどこに置くのがよいのか（環境変数で最初から指定する、DynamoDB などに置く、など）

### 実装 の記録

<!-- 実装まで進んだら書きます。 -->

- 変更したところと理由：`simplechat/lambda/index.py` の Bedrock へのリクエストに、システムプロンプト `"system": [{"text": "あなたは日本語で答えるアシスタントです。結論から先に、200字以内で簡潔に答えてください。"}]` を 1 か所加えた。基礎のログで、2 回とも `stopReason: max_tokens`（512 トークンで回答が途中で切れる）だったため。回答を短くすれば、切れなくなり、料金の約 9 割を占める出力トークンも減らせると考えた。`maxTokens` を増やす方法もあるが、切れはなくなる一方で出力の料金と応答時間が増えるので選ばなかった
- plan の差分（最後の行と、変わるリソース）：`Plan: 0 to add, 1 to change, 0 to destroy.`

```text
  # aws_lambda_function.chat will be updated in-place
      ~ source_code_hash               = "97za2F2JQ5p2DkQFhVZZKgsRebHPG5rElraaqnXIPoM=" -> "X1sZx9ugzxKPEk3Uw6X3AM1GSrz+SiT7b8/cZL9d6Ek="
```

  コードだけの変更なので、Lambda の `source_code_hash` だけが変わり、作り直し（replace）にはならない

- 変更の前後の結果（同じ質問での違い）：会話をクリアしてから、基礎と同じ 2 つの質問（「Terraform の state とは何か説明して」→ 同じ会話で「それを S3 に置く理由は？」）を送った

| | 1 問目 入力 / 出力 | 2 問目 入力 / 出力 | stopReason | 実行時間（2 問目） |
|---|---|---|---|---|
| 変更前 | 10 / 512 | 538 / 512 | max_tokens（2 回とも途中で切れた） | 3,111 ms |
| 変更後 | 43 / 143 | 201 / 136 | end_turn（2 回とも最後まで答えた） | 1,020 ms |

```text
2026-12-07T03:56:18.241000+00:00 2026/12/07/[$LATEST]32026890d1934ef4951102425d809d19 Using model: us.amazon.nova-lite-v1:0
2026-12-07T03:56:19.288000+00:00 2026/12/07/[$LATEST]32026890d1934ef4951102425d809d19 Bedrock response: {"output": {"message": {"content": [{"text": "Terraform の state（ステート）は、Terraformがインフラストラクチャを管理する際に使用するメタデータです。…（略）"}], "role": "assistant"}}, "stopReason": "end_turn", "usage": {"inputTokens": 43, "outputTokens": 143, "totalTokens": 186, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
2026-12-07T03:56:19.290000+00:00 2026/12/07/[$LATEST]32026890d1934ef4951102425d809d19 REPORT RequestId: 388ba84d-619f-45e7-97e2-0c771ea70f3e  Duration: 1049.34 ms    Billed Duration: 1050 ms      Memory Size: 128 MB     Max Memory Used: 92 MB
2026-12-07T03:56:21.937000+00:00 2026/12/07/[$LATEST]32026890d1934ef4951102425d809d19 Using model: us.amazon.nova-lite-v1:0
2026-12-07T03:56:22.955000+00:00 2026/12/07/[$LATEST]32026890d1934ef4951102425d809d19 Bedrock response: {"output": {"message": {"content": [{"text": "TerraformのstateをS3に保存する主な理由は、複数のチームメンバーが同じインフラを管理する際に競合を避け、安全に共有するためです。…（略）"}], "role": "assistant"}}, "stopReason": "end_turn", "usage": {"inputTokens": 201, "outputTokens": 136, "totalTokens": 337, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
2026-12-07T03:56:22.957000+00:00 2026/12/07/[$LATEST]32026890d1934ef4951102425d809d19 REPORT RequestId: 315cc89b-32b0-4788-8ede-88920c91b527  Duration: 1019.51 ms    Billed Duration: 1020 ms      Memory Size: 128 MB     Max Memory Used: 92 MB
```

  - システムプロンプトのぶん、1 問目の入力は 10 → 43 トークンに増えた（毎回 約 33 トークン上乗せされる）。一方で、2 問目の入力は、履歴に入る前の回答が短くなったので 538 → 201 に減った。出力が短いと、次の質問の入力も減る
  - 応答時間も 3.1 秒 → 1.0 秒になった。生成するトークン数が約 1/4 になったため
  - 基礎と同じ前提（月 20,000 回、平均 2 往復）で推論の月額を計算し直すと、入力 (43 + 201) / 2 = 122、出力 (143 + 136) / 2 ≒ 140 トークンで、入力 0.15 ドル ＋ 出力 0.67 ドル ≒ **0.82 ドル**（変更前 2.79 ドルの約 3 割）
  - 「200字以内」は守られておらず、回答は 2 つとも 267 字あった。それでも `max_tokens` で切れることはなくなった。システムプロンプトは目安で、上限を確実に守らせる仕組みは `maxTokens` のほうである
  - 途中で、誤ってコマンドの文字列を画面に送ってしまった。そのときの会話では、次の「それを S3 に置く理由は？」の「それ」が直前の話題（Lambda のログ）と解釈され、Lambda のログを S3 に置く理由が答えられた。履歴をそのまま送る作りなので、会話に紛れ込んだ内容が以降の回答を左右する。また、そのとき送った文字列に `Using model` が含まれていたため、ログの絞り込み（`--filter-pattern`）に `Processing message:` と、システムプロンプトを含む `Calling Bedrock invoke_model API with payload:` の行まで表示された。利用者の入力をそのままログに書くと、絞り込みや監視の結果が入力の内容で変わってしまう
- 戻し方と、戻した結果：`git restore simplechat/lambda/index.py` で戻し、`terraform plan` が `Plan: 0 to add, 1 to change, 0 to destroy.`（`aws_lambda_function.chat` の update in-place）になることを確かめてから apply した（`Apply complete! Resources: 0 added, 1 changed, 0 destroyed.`）

### 発展1 の記録

<!-- 発展1 まで進んだら書きます。API キーは書きません。 -->

- 接続先と、使ったモデル：A（外部の LLM API）。Gemini API の `gemini-3.5-flash-lite`（`terraform.tfvars` の `model_id = "gemini-3.5-flash-lite"`）。第1回から使っている API キーと無料枠を使った
- API の仕様（認証・リクエストとレスポンスの形）：

| 項目 | Bedrock（Nova、元のコード） | Gemini API（今回） |
|---|---|---|
| 呼び出し先 | `bedrock_client.invoke_model(modelId=...)` | `POST https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent`（`urllib.request` で呼ぶ。パッケージの追加なし） |
| 認証 | Lambda の実行ロール（IAM） | ヘッダー `x-goog-api-key` |
| 会話の履歴 | `messages`、役割 `user` / `assistant`、本文 `content: [{text}]` | `contents`、役割 `user` / `model`、本文 `parts: [{text}]` |
| 生成の設定 | `inferenceConfig`（`maxTokens: 512` など） | `generationConfig`（`maxOutputTokens: 512`、`temperature: 0.7`、`topP: 0.9`） |
| 回答 | `output.message.content[0].text` | `candidates[0].content.parts[].text`（`thought: true` の部分は除く） |
| 止まった理由 | `stopReason`（`end_turn` / `max_tokens`） | `finishReason`（`STOP` / `MAX_TOKENS`） |
| トークン数 | `usage.inputTokens` / `outputTokens` | `usageMetadata.promptTokenCount` / `candidatesTokenCount` |

  - 最初に `curl` で最小の 1 リクエスト（「桃太郎の話を3行で教えて」）を送った。`finishReason: STOP`、`promptTokenCount: 9`、`candidatesTokenCount: 35` で返った。本文と一緒に `thoughtSignature`（思考の署名）が返り、思考するモデルだと分かったので、回答から思考の部分を除くようにした。なお「3行で」と頼んだのに回答は 1 行だった
  - 実装の工夫：`MODEL_ID` が `gemini-` で始まるときだけ Gemini を呼び、それ以外は Bedrock を呼ぶように分けた（Bedrock の処理は `call_bedrock()` に関数としてまとめて残した）。画面とやりとりする履歴の役割は `assistant` のままにし、Gemini に送るときだけ `model` に変える。タイムアウトは 20 秒にして、API Gateway の上限（29 秒）より先に打ち切り、Lambda のログに原因が残るようにした。HTTP のエラーは、本文（`status` と `message`）をログに書いてから例外にした。429 は 500 ではなく 429 を画面に返す
- API キーの渡し方：`aws secretsmanager create-secret --name simplechat/gemini-api-key --secret-string "$GEMINI_API_KEY"` で、Terraform を通さずに Secrets Manager に保存した。`lambda.tf` では `data "aws_secretsmanager_secret"` で名前から ARN だけを読み、Lambda の環境変数 `GEMINI_SECRET_ARN` に渡した。実行ロールには、このシークレットだけを対象にした `secretsmanager:GetSecretValue` を、別のリソース `aws_iam_role_policy.chat_lambda_gemini_secret` で付けた。`index.py` はキーを最初の 1 回だけ読み、グローバル変数で使い回す（ログの `Loaded Gemini API key from Secrets Manager` は 1 回目の呼び出しにだけ出た）。plan は `Plan: 1 to add, 1 to change, 0 to destroy.` で、キーの値は plan にも state にも出ていない

```text
  # aws_iam_role_policy.chat_lambda_gemini_secret will be created
                      + Action   = "secretsmanager:GetSecretValue"
                      + Resource = "arn:aws:secretsmanager:us-east-1:<ACCOUNT_ID>:secret:simplechat/gemini-api-key-XXXXXX"
  # aws_lambda_function.chat will be updated in-place
              + "GEMINI_SECRET_ARN"       = "arn:aws:secretsmanager:us-east-1:<ACCOUNT_ID>:secret:simplechat/gemini-api-key-XXXXXX"
              ~ "MODEL_ID"                = "us.amazon.nova-lite-v1:0" -> "gemini-3.5-flash-lite"
Plan: 1 to add, 1 to change, 0 to destroy.
```

- 観測した失敗と、その原因・修正の根拠：

| 試したこと | 結果 | 原因・分かったこと |
|---|---|---|
| 役割を Bedrock と同じ `assistant` のまま送る（`curl`、「こんにちは」→「はい」→「続けて」） | **400 にならず 200**。回答は「どのようなことについてお話ししましょうか？」で、前の流れを踏まえていなかった | Gemini の役割は `user` / `model`。`assistant` でもエラーにならないため、変換を忘れても気づきにくい。そのため、送る前に必ず `model` に変換するようにした（変換後の Lambda では、2 問目が「前述の通り」と 1 問目の内容を踏まえて答えた） |
| モデル名を誤る（`gemini-9.9-nothing`） | 404 | 表の「接続」の失敗。URL のパスにモデル名が入るので、モデル名の誤りは 404 になる |
| API キーを誤る（`dummy`） | **400**（401 / 403 ではない） | Gemini は無効なキーを 401 / 403 ではなく 400 で返した。「400 なら JSON の誤り」と決めつけると、認証の失敗を見落とす。状態コードだけでなく、エラー本文の `status` / `reason` を見る必要があるので、Lambda ではエラー本文をログに残すようにした |
| Lambda から質問（2 問とも） | `finishReason: MAX_TOKENS`、出力 508 トークンで回答が途中で切れた | Bedrock の基礎と同じく、`maxOutputTokens: 512` に張り付いた。Gemini は Nova より長く、見出しや箇条書きの多い回答を返した。HTTP は 200 で、Lambda の画面にも途中までの回答が出るので、ログの `finishReason` を見ないと気づけない |

- 動作の結果（Lambda のログなど）：画面から基礎と同じ 2 つの質問を送り、2 問とも回答が返った（回答の本文は略）

```text
2026-12-07T04:03:50.362000+00:00 2026/12/07/[$LATEST]23fe991d67e24e6785c7294629d080f1 Using model: gemini-3.5-flash-lite
2026-12-07T04:03:50.779000+00:00 2026/12/07/[$LATEST]23fe991d67e24e6785c7294629d080f1 Loaded Gemini API key from Secrets Manager
2026-12-07T04:03:53.318000+00:00 2026/12/07/[$LATEST]23fe991d67e24e6785c7294629d080f1 Gemini response: {"candidates": [{"content": {"parts": [{"text": "Terraformの **state（ステート / 状態ファイル）** とは、…（略）", "thoughtSignature": "…（略）"}], "role": "model"}, "finishReason": "MAX_TOKENS", "index": 0}], "usageMetadata": {"promptTokenCount": 10, "candidatesTokenCount": 508, "totalTokenCount": 518, "promptTokensDetails": [{"modality": "TEXT", "tokenCount": 10}], "serviceTier": "standard"}, "modelVersion": "gemini-3.5-flash-lite", "responseId": "…"}
2026-12-07T04:03:53.323000+00:00 2026/12/07/[$LATEST]23fe991d67e24e6785c7294629d080f1 REPORT RequestId: e4137a6b-b21f-425f-beeb-eb8031414cf1  Duration: 4771.40 ms    Billed Duration: 5111 ms      Memory Size: 128 MB     Max Memory Used: 92 MB  Init Duration: 339.30 ms
2026-12-07T04:04:10.070000+00:00 2026/12/07/[$LATEST]23fe991d67e24e6785c7294629d080f1 Using model: gemini-3.5-flash-lite
2026-12-07T04:04:12.209000+00:00 2026/12/07/[$LATEST]23fe991d67e24e6785c7294629d080f1 Gemini response: {"candidates": [{"content": {"parts": [{"text": "TerraformのstateファイルをAmazon S3に置く（保存する）理由は、…（略）", "thoughtSignature": "…（略）"}], "role": "model"}, "finishReason": "MAX_TOKENS", "index": 0}], "usageMetadata": {"promptTokenCount": 528, "candidatesTokenCount": 508, "totalTokenCount": 1036, "promptTokensDetails": [{"modality": "TEXT", "tokenCount": 528}], "serviceTier": "standard"}, "modelVersion": "gemini-3.5-flash-lite", "responseId": "…"}
2026-12-07T04:04:12.223000+00:00 2026/12/07/[$LATEST]23fe991d67e24e6785c7294629d080f1 REPORT RequestId: 7d3ab4c5-65c7-4613-b4b3-a19d6a41f69e  Duration: 2152.48 ms    Billed Duration: 2153 ms      Memory Size: 128 MB     Max Memory Used: 92 MB
```

  - 1 回目は 4.8 秒（コールドスタート 0.34 秒、Secrets Manager からキーを読むのに約 0.4 秒を含む）、2 回目は 2.2 秒。Bedrock の基礎（共有の Bedrock への切り替え込みで 9.2 秒、切り替え後 3.1 秒）より速かった。共有の Bedrock への切り替え（自分のアカウントでの失敗と再試行）がなくなったためでもある
  - 2 問目の回答は「S3 をバックエンドに使うときは、通常 DynamoDB を組み合わせてロックする」と説明していた。しかしこの演習の state は、S3 のロックファイル（`use_lockfile = true`）でロックしていて、DynamoDB は使っていない。もっともらしい回答でも、今の仕様とずれていることがある

- 元に戻した結果（発展2 に進む場合。plan の最後の行と、ログの `Using model:`）：`git restore simplechat/lambda/index.py simplechat/terraform/lambda.tf simplechat/terraform/variables.tf` で戻し、`terraform.tfvars` の `model_id` を `us.amazon.nova-lite-v1:0` に書き直して plan と apply をした（Secrets Manager の権限 `aws_iam_role_policy.chat_lambda_gemini_secret` の削除と、Lambda の更新）。そのあと画面から質問し、ログが `2026-12-07T04:08:20 … Using model: us.amazon.nova-lite-v1:0` になったことを確かめた。コードが変わったので、ログストリームも新しい実行環境のもの（`[$LATEST]c3eb…`）に変わった。発展2 を始める前に `git status` で `simplechat/` に変更がないこと、`terraform plan` が `No changes.` になることも確かめた。Secrets Manager のシークレットは残っているので、片付けのときに削除する

### 発展2 の記録

<!-- 発展2 まで進んだら書きます。plan やログは、必要な部分を貼り付けてかまいません（アカウント ID・メールアドレスは伏せます。plan は STEP 3 の手順 5 のコマンドの結果から貼ります）。 -->

- 2-1 判断の基準（Green を出す前に決めたもの）：
  1. Green のエラー（500、ログの `Error` の行）が 0 件
  2. Green の応答時間（コールドスタートの行を除いた `Duration` の中央値）が、Blue の 2 倍以下
  3. 回答が途中で切れていない（ログの `stopReason` が `end_turn`）。基礎で `max_tokens` の切れを見落としかけたので、エラー件数とは別の基準にした
  4. Green の呼び出しが 3 件未満、またはコールドスタートを除いた応答時間が少なすぎるときは、さらに 30 回呼んでから判断する
- 2-1 Green の変更：`terraform.tfvars` の `model_id` を `us.amazon.nova-lite-v1:0` → `us.amazon.nova-micro-v1:0`（コードは変えない）。Blue はバージョン 1（nova-lite）、Green はバージョン 2（nova-micro）
- 2-1 各段階の plan の最後の行（エイリアス化・カナリア・切り替え・切り戻し）：

| 段階 | plan の最後の行 | 変わるリソース |
|---|---|---|
| エイリアス化 | `Plan: 3 to add, 3 to change, 2 to destroy.` | `aws_lambda_alias.live` を作成、`aws_lambda_permission.api_gateway` と `aws_api_gateway_deployment.chatbot` を置き換え（must be replaced）、`aws_api_gateway_integration.chat_post`・`aws_api_gateway_stage.prod`・`aws_lambda_function.chat`（`publish`）を更新 |
| カナリア（10%） | `Plan: 0 to add, 2 to change, 0 to destroy.` | `aws_lambda_function.chat`（`MODEL_ID` が nova-micro に、`version = "1" -> (known after apply)`）、`aws_lambda_alias.live`（`additional_version_weights` を追加） |
| 切り替え | `Plan: 0 to add, 1 to change, 0 to destroy.` | `aws_lambda_alias.live` の `function_version = "1" -> "2"`、`routing_config` を削除 |
| 切り戻し | `Plan: 0 to add, 1 to change, 0 to destroy.` | `aws_lambda_alias.live` の `function_version = "2" -> "1"` |

  - エイリアス化の apply の直後、画面から質問すると 500 が返った。Lambda のログには何も出ておらず、API Gateway から Lambda に届いていなかった。`aws apigateway test-invoke-method` で API Gateway に呼び出しをさせると、呼び出し先が `…:function:simplechat-chat:live` になっていて、200 と `X-Amz-Executed-Version=1` が返った。置き換えた許可（`aws_lambda_permission` に `qualifier` を加えると置き換えになる）が反映されるまでの間だったと考えられる。置き換えは「消してから作る」ので、その間は利用者に 500 が見える。本番では、許可を `create_before_destroy` にする、または別の `statement_id` で先に新しい許可を作ってから古いものを消す、といった順番の工夫が必要だと思った
- 2-1 カナリアの結果（バージョンごとの回数、ログで見た違い）：エイリアス `live` を `aws lambda invoke` で 30 回 × 2 セット呼んだ

| | 1 回目の 30 回 | 2 回目の 30 回 | エラー | 応答時間の中央値（コールドスタート除く） | stopReason | 出力トークン |
|---|---|---|---|---|---|---|
| v1 Blue（nova-lite） | 27 | 26 | 0 | 519 ms（55 件） | すべて end_turn | 50〜95 |
| v2 Green（nova-micro） | 3 | 4 | 0 | 401 ms（6 件）＝ Blue の 0.77 倍 | すべて end_turn | 31〜32 |

  - 1 回目の 30 回では Green が 3 回で、件数の基準は満たしたが、コールドスタートを除いた応答時間が 1 件しかなく比べられなかった。基準 4 に従って、もう 30 回呼んだ。合計 60 回中 7 回（11.7%）が Green で、指定した 10% に近い
  - 1 回目のセットでは、Green を 3 回呼んだのにログには 2 件しか出ていなかった。ログの取り込みが呼び出しより遅れるためで、2 回目は 20 秒待ってからログを取り、件数が合った。ログで判断するときは、取り込みの遅れも考える必要がある
  - コールドスタートは、v1 が 6,333 ms（Init 331 ms）、v2 が 6,426 ms（Init 281 ms）だった。Init（起動）は 0.3 秒程度で、残りの大半は、新しい実行環境ごとに自分のアカウントの Bedrock で失敗してから共有の Bedrock に切り替える時間だった（切り替えたことは、実行環境の中の変数にしか覚えていないため）。バージョンを増やすと実行環境も別になるので、この遅れがバージョンごとに起きる
- 2-1 切り替えたか、切り戻したか、その理由：切り替えた。Green はエラー 0 件、応答時間の中央値は Blue の 0.77 倍（2 倍以下）、回答はすべて `end_turn` で、4 つの基準をすべて満たした。切り替えたあと、エイリアスを 10 回呼んで 10 回ともバージョン 2 が答えることを確かめた。そのあと、手順どおり切り戻した（10 回ともバージョン 1）。なお、nova-micro の回答は nova-lite より短かった（`Hello` への返事で 31〜32 トークンと 50 トークン前後）。今回の基準は「エラー・速さ・切れていないこと」だけで、回答の質（内容が十分か）は見ていない。本当に切り替えるなら、決まった質問で回答を比べる基準も必要だと思った
- 2-1 切り戻しにかかった時間：Terraform では、`terraform plan` が 16.6 秒、`terraform apply` が 12.4 秒で、合計 約 29 秒（plan を読んで確かめる時間は別）。古いバージョン 1 は消えずに残っているので、Lambda を作り直さず、エイリアスの向き先を変えるだけで戻せた
- 2-1 Terraform を通さずに切り戻したときの plan と、どちらにそろえたか：`aws lambda update-alias --function-version 1` は 1.8 秒で終わった（Terraform の約 1/16）。そのあとエイリアスを CLI で 2 に動かした状態で `terraform plan` を実行すると、次のずれが出た

```text
  # aws_lambda_alias.live will be updated in-place
      ~ function_version = "2" -> "1"
Plan: 0 to add, 1 to change, 0 to destroy.
```

  コード（`terraform.tfvars` の `stable_version = "1"`）に合わせ、apply してエイリアスを 1 に戻した。理由：tfvars は「Blue を使う」という判断の記録で、CLI の変更を残したままにすると、次に誰かが別の目的で apply したときに、黙って 1 に戻ってしまう（plan を読まなければ気づかない）。緊急時は CLI で数秒で戻すのがよいが、その直後に tfvars も同じ値に直し、plan が `No changes` になるところまでそろえて、はじめて切り戻しが終わったと考える
- 2-2 使った AI と、指示（貼り付け）：Codespaces の VS Code の GitHub Copilot（エージェント、Interactive、**Manual permissions**＝コマンドの実行ごとに確認する設定。自動承認は使わない）。Green の変更と基準は 2-1 と変えた

```text
simplechat の Lambda を、エイリアス live の重み付けで Blue/Green に切り替える作業を手伝ってください。
作業するディレクトリは simplechat/terraform です。手順は lectures/07/problem.md の「2-1」と同じです。
今の状態：エイリアス live はバージョン 1（Blue）を指しています。terraform.tfvars には stable_version = "1"、canary_weight = 0 が書いてあります。ターミナルでは AWS_PROFILE が設定済みです。

Green の変更：simplechat/lambda/index.py の maxTokens を 16 にする（わざと小さくして、回答が途中で切れる Green にする）。stable_version は "1" のまま、canary_weight は 0.2 にする。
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

  - 始める前に `model_id` を nova-lite に戻して apply し、バージョン 3（バージョン 1 と同じ設定）ができた状態から始めた。Blue（v1）と Green の違いを `maxTokens` の 1 か所だけにするため
  - 作業の途中で、AI が「`AWS_PROFILE` が未設定と判定され plan を始められない。想定と違うので推測せずに止まる」と質問してきた（Copilot のツールが使うシェルには、自分のターミナルの環境変数が引き継がれなかった）。profile 名だけを答え、コマンドごとに `export AWS_PROFILE=…` を付けること、ログインが切れていたら自分で `aws sso login` をせずに止まること、最初に実行先のロールを確かめて報告することを追加で指示した
- 2-2 ① デプロイの報告と、自分の判断：AI の報告は「`Plan: 0 to add, 2 to change, 0 to destroy`、変更は `aws_lambda_function.chat`（新しい Green バージョン）と `aws_lambda_alias.live`（v1 を保ち、新バージョンに 20%）、API Gateway などの変更・削除はなし、`maxTokens = 16`・`stable_version = "1"`・`canary_weight = 0.2`、適用する plan は `/tmp/simplechat-green-canary.tfplan`」。確認の欄に「承認」と入力した。件数と変わるリソースは、2-1 のカナリアの plan（`0 to add, 2 to change`）と同じ形だったので、適用してよいと判断した。ただし、この報告には**実行先のアカウント・ロールの確認が入っていなかった**（problem.md の ① で報告させる項目で、追加でも指示していた）。承認の時点では、その抜けに気づかなかった
- 2-2 ② カナリアの状況の報告と、自分の判断：AI の報告（30 回の呼び出し、コールドスタート各 1 件を除いて集計）

| バージョン | 呼び出し | エラー | 応答時間（コールドスタート除く） | stopReason |
|---|---|---|---|---|
| v1 Blue | 23 | 0 | 22 件、平均 1,272 ms（中央値 1,209 ms） | `end_turn` 23 件 |
| v4 Green | 7 | 0 | 6 件、平均 382 ms（中央値 397 ms） | `max_tokens` 7 件 |

  AI は「エラーは 0 件で、応答時間も基準内だが、Green の 7 回すべてが `max_tokens` で、回答が途中で切れるので基準に不合格。切り戻しを提案」と報告し、「承認をもらったら切り戻しの plan を作る（ここでは apply しない）」と、承認の意味を自分で区切った。「承認」と入力した。`stopReason` まで見て、決めた基準のうち「途中で切れない」に反しているという理由が基準と対応していたので、切り戻しは妥当と判断した。problem.md の注意にあった「AI が回数とエラーだけを数えて `stopReason` を見ない」ということは、今回は起きなかった
- 2-2 ③ 切り替えの報告と、自分の判断：AI の報告は「`Plan: 0 to add, 1 to change, 0 to destroy`、変更は `aws_lambda_alias.live` だけ、`function_version` は 1 のまま、Green（v4）への重み 0.2 を外す、適用する plan は `/tmp/simplechat-live-rollback.tfplan`」。「承認」と入力した。適用後、AI は `get-alias` でエイリアスが v1・振り分けなしになったことと、3 回の呼び出しがすべて v1・HTTP 200 であることを確かめて報告した。自分でも `get-alias` で `{"v": "1", "r": null}` を確かめた
- 2-2 AI の誤り・ルールに反した動き、自分で行った 2-1 との違い：
  - 守れていたこと：3 か所すべてで止まり、確認の欄（Ask User）で承認を求めた。`terraform apply` には、承認した保存済みの plan ファイルだけを渡し、`-auto-approve` は使わなかった。destroy や state の操作はしなかった。想定と違う（`AWS_PROFILE` がない）ときに推測せずに止まった。`stopReason` まで見て、正しく切り戻しを提案した
  - **実行先の確認を報告しなかった**：内部で `aws sts get-caller-identity` を実行していたが、結果を報告に入れず、① の承認を求めた。自分もそれに気づかずに承認した。AI の要約が「必要な項目をすべて含んでいるか」を、人が点検しないと抜けは通ってしまう
  - **呼び出しに使う質問を、断りなく `Hello` から変えた**：「空が青い理由を詳しく説明して」という長い英語の質問に変えた。Green の切れを見つけやすくするためという説明で、`maxTokens` が効く入力を選んだ点は理にかなっている。しかし 2-1 と条件が変わり、Blue の応答時間は 2-1 の 519 ms から 1,209 ms（中央値）に延びた。Green が「Blue の約 0.3 倍で速い」のは、16 トークンで切れて生成が短いからで、応答時間の基準は、壊れた Green を「速いので良い」と見せる向きに働いていた。速さの基準だけで判断していたら、切り替えていたかもしれない
  - **`index.py` の `maxTokens = 16` を元に戻さなかった**：エイリアスは v1 に戻ったが、コードは壊れた Green のままだった。このまま別の変更を apply すると、壊れたコードから新しいバージョンができる。2-1 の手順 6 の注意（コードを元に戻すと新しいバージョンができる）にあたるところで、AI は「切り戻し＝エイリアスを戻すこと」とだけ解釈していた。自分で `git restore` して戻し、plan（`Plan: 0 to add, 1 to change, 0 to destroy.`、`aws_lambda_function.chat` の更新だけでエイリアスは v1 のまま）を確かめてから apply した（`Apply complete! Resources: 0 added, 1 changed, 0 destroyed.`、そのあとの plan は `No changes.`）
  - **頼んでいないファイルまで読んだ**：アカウント ID を含む `backend.hcl`、前の段階の `canary.log` と `day7.tfplan` などを読んでいた（canary.log と tfplan は大きすぎて読めなかったと報告）。禁止はしていなかったが、AI は自分と同じ権限で何でも読めるので、「読んでよいもの」も指示に入れるべきだった
  - 2-1 との違い：作業の速さは AI のほうが速く、集計（バージョンごとの中央値・stopReason）も自分で書いたスクリプトで正確に出した。一方で、自分で行った 2-1 では、各段階の plan を自分の目で読み、条件（呼び出しの質問）も揃えていた。2-2 では、承認するときに見ていたのは AI の要約と集計で、plan の本文は見ていない。AI のやり方が「理にかなっているが、頼んでいない変更」を含むとき、要約だけでは気づけないことが分かった。承認のときは、報告の項目が指示どおりそろっているか、条件が前回と同じかを確かめる、という手順を人の側でも決めておく必要がある

## 片付け

<!-- 宿題まで書き終え、もう AWS を使わないと決めたときに片付けて、この欄を書いて push します。
     期限を過ぎても発展を続ける場合は「後で行う」を選んで予定の時期を書き、片付けたらこの欄を書き直して push します。 -->

- 片付けの状況：済（2026-12-07）
- `terraform destroy` の最後の行：`terraform destroy` を実行した（最後の行の出力は控えていない）。削除後の確認で、CloudFront・Lambda・API Gateway・Cognito がすべて 0 件になったことを確かめた
- state 用のバケットの削除（`delete-state-bucket.sh` の最後の行。バケット名に含まれるアカウント ID は伏せます）：`delete-state-bucket.sh` を実行した（最後の行の出力は控えていない）。`aws s3api list-buckets` で、名前に `simplechat` または `tfstate` を含むバケットが 0 件になったことを確かめた
- そのほか：発展1 で作った Secrets Manager のシークレット `simplechat/gemini-api-key` も `--force-delete-without-recovery` で削除し、`aws secretsmanager list-secrets` が空になったことを確かめた。CloudWatch Logs のロググループも残っていなかった
- 確認に使ったコマンド：`aws s3api list-buckets`、`aws cloudfront list-distributions`、`aws lambda list-functions`、`aws apigateway get-rest-apis`、`aws cognito-idp list-user-pools`、`aws secretsmanager list-secrets`、`aws logs describe-log-groups`（アカウント ID が出ないよう、件数や名前だけを表示した）
