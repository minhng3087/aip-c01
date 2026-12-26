# Amazon API Gateway

> 参照ページ: p.357–363

## Amazon API Gateway の基本

> 参照ページ: p.357–362

### 例：サーバーレス API の構築

> 参照ページ: p.357

![サーバーレス API の構成例（スライド p.357）](images/02_p357_serverless_api.png)

### API Gateway の機能

> 参照ページ: p.358

| 観点 | 内容 |
|---|---|
| **AWS Lambda + API Gateway** | **管理するインフラがない** |
| **プロトコル** | **WebSocket プロトコル**をサポート |
| **バージョン管理** | API のバージョニングを扱う（v1、v2 など） |
| **環境** | 複数の環境を扱う（dev、test、prod など） |
| **セキュリティ** | **認証（Authentication）と認可（Authorization）**を扱う |
| **API キーとスロットリング** | **API キー**の作成、リクエストの**スロットリング** |
| **API の定義** | **Swagger / Open API** のインポートで API をすばやく定義 |
| **リクエストとレスポンス** | **変換と検証** |
| **生成** | SDK と API 仕様の生成 |
| **キャッシュ** | API レスポンスのキャッシュ |

### 統合の種類（Integrations High Level）

> 参照ページ: p.359

| 観点 | Lambda Function | HTTP | AWS Service |
|---|---|---|---|
| **できること** | Lambda 関数を呼び出す | バックエンドの HTTP エンドポイントを公開する | API Gateway を通じて**任意の AWS API** を公開する |
| **例** | – | オンプレミスの内部 HTTP API、Application Load Balancer など | AWS Step Functions のワークフローの開始、SQS へのメッセージ送信 |
| **使う理由** | AWS Lambda をバックエンドとする **REST API を簡単に公開**できる | **レート制限、キャッシュ、ユーザー認証、API キー**などを追加する | **認証の追加、公開デプロイ、レート制御**など |

### AWS Service 統合の例：Kinesis Data Streams

> 参照ページ: p.360

![API Gateway と Kinesis Data Streams の統合例（スライド p.360）](images/02_p360_kinesis_integration.png)

### エンドポイントタイプ（Endpoint Types）

> 参照ページ: p.361

| 観点 | Edge-Optimized（デフォルト） | Regional | Private |
|---|---|---|---|
| **対象** | **グローバル**のクライアント | **同じリージョン内**のクライアント | **自分の VPC からのみ**アクセスできる |
| **仕組み** | リクエストは **CloudFront の Edge ロケーション**を経由する（レイテンシーが改善） | 手動で CloudFront と組み合わせることもできる（キャッシュ戦略とディストリビューションをより細かく制御できる） | **interface VPC endpoint（ENI）**を使う |
| **ポイント** | API Gateway 自体は**1 つのリージョンにだけ**存在する | – | **リソースポリシー**でアクセスを定義する |

### セキュリティ

> 参照ページ: p.362

| ユーザー認証の方法 | 向いている場面 |
|---|---|
| **IAM Roles** | **内部アプリケーション**に便利 |
| **Cognito** | **外部ユーザー**の ID（例：モバイルユーザー） |
| **Custom Authorizer** | **独自のロジック** |

**Custom Domain Name の HTTPS** は **AWS Certificate Manager（ACM）**との統合で保護する。

| 項目 | 条件 |
|---|---|
| **Edge-Optimized エンドポイントの証明書** | **us-east-1** に置くことが必須 |
| **Regional エンドポイントの証明書** | **API Gateway のリージョン**に置くことが必須 |
| **DNS** | **Route 53** で **CNAME または A-alias レコード**の設定が必須 |

## Amazon API Gateway と生成 AI アプリケーション

> 参照ページ: p.363

| 用途 | 内容 |
|---|---|
| **フロント** | **フィードバック収集**のフロント、**モデル**のフロントとして使う |
| **usage plans** | **モデルのキャパシティ**と**クライアントの要件**に基づいて決める。スロットリング：約 10〜50 リクエスト/秒、バーストキャパシティ：約 2〜3 倍 |
| **レスポンスのフィルタリング** | – |
| **リトライ戦略** | **モデルがタイムアウトしたとき**の再試行 |
| **トークン上限の管理** | **Request validator + JSON schema の定義**で制約を強制できる |
| **ルーティングロジック** | **リクエスト変換（request transformations）**で実装する |
| **必須フィールドの検証** | – |
