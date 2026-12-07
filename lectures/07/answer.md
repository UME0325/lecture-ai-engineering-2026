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

- どこまで進んだか：実装（以降、発展1・発展2 を進行中）
- やったこと：Terraform で simplechat を自分の AWS アカウントにデプロイし、plan の内容（作成のみ・権限・Lambda の設定）を確かめてから apply した。公開 URL でログインと回答を確かめ、ログイン前の API が 401 になること、Lambda のログのトークン数と実行時間を確かめた。ログの値から推論の月額を試算した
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

- AI ツールを使った箇所と、自分で確かめた範囲：Claude（Claude Code）に、手順の案内、plan の確認項目の整理、answer.md の下書き、月額試算の計算を手伝わせた。AWS へのログイン・plan と apply の実行・画面でのログインと質問・`curl` とログの取得は自分で行い、plan の件数と権限、401、ログの `usage` と `stopReason` は出力を自分で見て確かめた
- 気づき・疑問：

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
- 戻し方と、戻した結果：

### 発展1 の記録

<!-- 発展1 まで進んだら書きます。API キーは書きません。 -->

- 接続先と、使ったモデル：
- API の仕様（認証・リクエストとレスポンスの形）：
- API キーの渡し方：
- 観測した失敗と、その原因・修正の根拠：
- 動作の結果（Lambda のログなど）：
- 元に戻した結果（発展2 に進む場合。plan の最後の行と、ログの `Using model:`）：

### 発展2 の記録

<!-- 発展2 まで進んだら書きます。plan やログは、必要な部分を貼り付けてかまいません（アカウント ID・メールアドレスは伏せます。plan は STEP 3 の手順 5 のコマンドの結果から貼ります）。 -->

- 2-1 判断の基準（Green を出す前に決めたもの）：
- 2-1 Green の変更：
- 2-1 各段階の plan の最後の行（エイリアス化・カナリア・切り替え・切り戻し）：
- 2-1 カナリアの結果（バージョンごとの回数、ログで見た違い）：
- 2-1 切り替えたか、切り戻したか、その理由：
- 2-1 切り戻しにかかった時間：
- 2-1 Terraform を通さずに切り戻したときの plan と、どちらにそろえたか：
- 2-2 使った AI と、指示（貼り付け）：
- 2-2 ① デプロイの報告と、自分の判断：
- 2-2 ② カナリアの状況の報告と、自分の判断：
- 2-2 ③ 切り替えの報告と、自分の判断：
- 2-2 AI の誤り・ルールに反した動き、自分で行った 2-1 との違い：

## 片付け

<!-- 宿題まで書き終え、もう AWS を使わないと決めたときに片付けて、この欄を書いて push します。
     期限を過ぎても発展を続ける場合は「後で行う」を選んで予定の時期を書き、片付けたらこの欄を書き直して push します。 -->

- 片付けの状況：済 / 後で行う（予定の時期：　　）
- `terraform destroy` の最後の行：
- state 用のバケットの削除（`delete-state-bucket.sh` の最後の行。バケット名に含まれるアカウント ID は伏せます）：
