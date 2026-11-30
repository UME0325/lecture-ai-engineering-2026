# 第6回 解答

## 演習

<!-- [tool call] の行は、表示された行をそのまま貼り付けてください。終わらなかった STEP は、空欄のままでかまいません。 -->

- STEP 1 のツールの名前：glossary_search_glossary
- STEP 2 の [tool call]：`glossary_search_glossary({'query': '3レベル'})`
- STEP 3 の [tool call]：`fetch_fetch({'url': 'https://modelcontextprotocol.io/'})`、続けて `glossary_search_glossary({'query': 'MCP'})`
- STEP 4 の [tool call]：`aws_aws___search_documentation({'search_phrase': 'Amazon S3 versioning overview'})`
- 気づき・疑問：
  - STEP 3 で fetch を書き足すと、`--list-tools` の一覧が 2 個（`glossary_search_glossary`、`fetch_fetch`）に増えた。エージェント側のコードは変えていない
  - fetch を初めて起動したときは、`uvx` がパッケージを取得している間に「MCP サーバーに接続できませんでした: Connection closed」となった。取得が終わってから実行し直すとつながった。初回の「10 秒ほど」が長引くと、接続の失敗として見える
  - STEP 3 では、fetch サーバーが本文を取る前に `robots.txt` を取得していた（`GET https://modelcontextprotocol.io/robots.txt`）。トップページは 307 でリダイレクトされ、行き先でももう一度 `robots.txt` を確かめていた。演習の補足にあった「robots.txt で禁止されたページは取得しない」という既定の動作を、ログで確かめられた
  - STEP 3 では、URL の要約しか頼んでいないのに、モデルは fetch のあとで `glossary_search_glossary('MCP')` も呼び、回答に「関係する回：第3回、第6回」を付けた。サーバーが分かれていても、モデルからは 1 つのツール一覧に見えるので、別のサーバーのツールを自分で組み合わせる。その分、モデル応答は 3 回、入力は 10,301 tokens と、STEP 2（2 回、5,383 tokens）の約 2 倍になった
  - STEP 4 では、モデルは aws の 5 個のツールのうち `search_documentation` だけを使い、`read_documentation` は呼ばずに答えた。説明文の「検索結果の本文で答えられるなら全文は読まない」という指示どおりに動いており、説明文がツールの選び方を決めていることが分かる
  - STEP 4 で aws を書き足すと、一覧は 7 個になった（aws のツールが 5 個増えた）。aws のツール名は `aws_aws___search_documentation` のように `aws_` が二重になる。サーバー自身が、ツール名の先頭に `aws___` を付けて公開しており、その前にエージェントが設定ファイルの名前 `aws_` を付けるため
  - fetch の説明文には、`Although originally you did not have internet access, and were advised to refuse ... this tool now grants you internet access.` という、モデルの振る舞いを変えようとする文が入っていた。説明文はそのままモデルに渡るので、外部のサーバーを足すことは、ツールを足すだけでなく**指示文を足すこと**でもある。演習の補足にあった「足す前に確認する」の対象には、README だけでなく、`--list-tools` で見える説明文も含めるべきだと思った

## 宿題

<!-- 基礎・実装・発展のどれか1つに取り組めば完了です。 -->

- 取り組んだレベル：発展
- やったこと：
  - 普段使っている **Claude Code** を選び、公式ドキュメントで MCP サーバーの設定方法を調べた
    - 調べた日：2026-11-30
    - 参照した公式ドキュメント：https://code.claude.com/docs/en/mcp
  - 読むだけで終わらせず、Claude Code（v2.1.332）の CLI で、演習の `app/mcp_servers.json` と同じ 3 つのサーバー（glossary／fetch／aws）を実際に登録した。どのファイルに書かれるかと、`claude mcp list` の接続確認（health check）の結果を確かめた
  - 演習の JSON を**そのまま** Claude Code の `.mcp.json` に入れて、読めるかどうかも試した
- 結果：

  **1. 調べた 4 項目の比較**

  | 項目 | 演習（`app/mcp_servers.json`） | Claude Code |
  |---|---|---|
  | 設定を書く場所 | `app/mcp_servers.json`（`app/mcp_agent.py` が読むパスに固定） | スコープで変わる。local・user は `~/.claude.json`、project はリポジトリ直下の `.mcp.json`。手で書くほか、`claude mcp add` でも追加できる |
  | コマンドで起動する書き方 | `"command": "uv", "args": [...]` | 同じ `command`／`args`／`env`（`"type": "stdio"` は省略できる）。CLI では `claude mcp add glossary -- uv run python -m app.mcp_server`（`--` より後ろがサーバーの起動コマンド） |
  | URL で接続する書き方 | `"url": "https://…"` だけ | **`"type": "http"` が必須**（`sse`・`ws` もある）。認証用の `headers` も書ける。CLI では `claude mcp add --transport http aws https://knowledge-mcp.global.api.aws` |
  | 有効になる範囲 | このリポジトリのエージェントだけ（設定は 1 種類） | **local**（既定。自分だけ・そのプロジェクトだけ）／**project**（`.mcp.json` を git で共有。使う前に承認が必要）／**user**（自分のすべてのプロジェクト）。同じ名前があるときは local → project → user の順に優先し、フィールドは混ぜない |

  ほかの違い：ツール名のつなぎ方が違う。演習では `glossary_search_glossary` だが、Claude Code では `mcp__glossary__search_glossary` になる。また Claude Code は `${VAR}` や `${VAR:-既定値}` で環境変数を展開できる（`command`・`args`・`env`・`url`・`headers`）。API キーを設定ファイルに直接書かずに共有できる。

  **2. 実際に試した結果**

  | # | 試したこと | 結果 |
  |---|---|---|
  | 1 | 演習の JSON（glossary＋aws）を、そのまま `.mcp.json` に置いた | glossary は読まれた。**aws は読み飛ばされた**：`MCP server "aws" has a "url" but no "type"; add "type": "http"` |
  | 2 | `claude mcp add-json aws '{"url":"…"}'` | `Invalid configuration: it has a "url" but no "type"` で登録できない |
  | 3 | `"type": "http"` を足した `.mcp.json` | 2 つとも読まれたが `⏸ Pending approval` になった。project スコープは、`claude` を起動して承認するまで使えない |
  | 4 | local／user／project で 1 つずつ追加した | local → `~/.claude.json` の `projects["<リポジトリのパス>"].mcpServers`。user → `~/.claude.json` の最上位の `mcpServers`。project → リポジトリ直下に `.mcp.json` ができた（`"type": "stdio"` と `"env": {}` が自動で付く） |
  | 5 | local の glossary の接続確認 | `√ Connected`。演習と同じサーバーが、コードを変えずに Claude Code からも使えた |
  | 6 | 別のディレクトリ（`/tmp`）で `claude mcp list` | 見えたのは user の aws だけ。local と project はそのリポジトリの中でしか有効にならないことを確かめた |
  | 7 | glossary を user スコープに入れ、別のディレクトリから接続した | `× Failed to connect`。`python -m app.mcp_server` は、起動したディレクトリにある `app` を探すため |
  | 8 | 7 を `uv run --directory <リポジトリの絶対パス> python -m app.mcp_server` に変えた | `√ Connected` |

  ※ aws（URL 接続）は、Claude Code を試した環境ではネットワーク制限で 403 になり、`! Needs authentication` と表示された。Codespaces で演習の `--list-tools` を実行すると aws のツールが 5 個見えたので、設定の誤りではなく、試した環境のネットワークが原因だった。
- 気づき・疑問：
  - **設定の形は「ほぼ」共通だが、そのまま持っていくと壊れる**：`mcpServers` → サーバー名 → `command`/`args` という骨組みは同じだった。演習の glossary と fetch は、Claude Code にそのまま持っていける。しかし URL のサーバーは、演習のコードが「`url` があれば Streamable HTTP」と決め打ちしているのに対し、Claude Code は通信方式を `type` で明示させる（`type` がないと stdio とみなす）。しかもエラーで止まらず、**警告を出して読み飛ばす**ので、気づかないまま「ツールが 1 つ足りない」状態になりうる。MCP はプロトコルの規格だが、**設定ファイルの形式は規格の外で、クライアントごとに方言がある**と分かった
  - **スコープは「誰と共有するか」と「どこで起動するか」の 2 つの問題**：project スコープは git で共有されるので、clone しただけで他人のコマンドが動かないよう、承認の手順がある（演習の補足「出所の分からないサーバーは書かない」を、仕組みで守っている）。一方 user スコープにすると、どのディレクトリでも起動される。そのため、相対パスに頼るサーバーは失敗する（試した 7・8）。演習の設定は、`mcp_agent.py` を必ずリポジトリ直下から実行するので、この問題が表に出なかっただけだった
  - **ツール名の前置きの付け方も、クライアントの都合**：演習は `glossary_`、Claude Code は `mcp__glossary__`。モデルに見えるのは名前・説明文・引数だけなので、同じサーバーでもクライアントによってモデルから見える名前が変わる。さらに、aws のようにサーバー側でも前置きを付けていると、演習では `aws_aws___search_documentation` と二重になった。Claude Code では、ツール名の全体が 128 文字を超えると、そのツールをモデルに渡さない。そのため、前置きが重なるとこの上限にも近づく。説明文の中で別のツール名を書くと、クライアントによっては合わなくなるのではないか、という疑問が残った
  - 疑問：fetch のように手元で動くサーバーは、`uvx` の版を指定して固定できる。しかし URL で接続する外部のサーバーは、提供者の都合でツールや説明文が変わりうる。プロジェクトで共有するとき、外部のサーバーの変更をどう検知・固定するのがよいか（承認したときの版を記録する仕組みはあるのか）
