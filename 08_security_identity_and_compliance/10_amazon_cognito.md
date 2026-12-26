# Amazon Cognito

> 参照ページ: p.502–507

## Amazon Cognito とは

> 参照ページ: p.502

- Web アプリケーションやモバイルアプリケーションを利用するための **ID をユーザーに与える**

| 観点 | **Cognito User Pools** | **Cognito Identity Pools（Federated Identity）** |
|---|---|---|
| **役割** | アプリのユーザーに**サインイン機能**を提供する | ユーザーに **AWS 認証情報**を提供し、**AWS リソースに直接アクセス**できるようにする |
| **統合** | **API Gateway**、**Application Load Balancer** | **Cognito User Pools** を ID プロバイダーとして統合する |

- **Cognito vs IAM** のキーワード：「**hundreds of users**（数百人のユーザー）」「**mobile users**（モバイルユーザー）」「**authenticate with SAML**（SAML で認証）」

## Cognito User Pools（CUP）：ユーザー機能

> 参照ページ: p.503

- Web アプリとモバイルアプリ向けに、**サーバーレスのユーザーデータベース**を作成する

| 機能 | 内容 |
|---|---|
| **シンプルなログイン** | ユーザー名（またはメールアドレス）とパスワードの組み合わせ |
| **パスワードリセット** | パスワードをリセットできる |
| **検証** | **メールアドレスと電話番号**の検証 |
| **多要素認証（MFA）** | 対応 |
| **Federated Identities** | **Facebook、Google、SAML** などのユーザー |

## Cognito User Pools（CUP）：統合（Integrations）

> 参照ページ: p.504

### API Gateway との統合

> 参照ページ: p.504

![Cognito User Pools と API Gateway の統合（スライド p.504）](images/10_p504_cup_api_gateway.png)

### Application Load Balancer との統合

> 参照ページ: p.504

![Cognito User Pools と Application Load Balancer の統合（スライド p.504）](images/10_p504_cup_alb.png)

## Cognito Identity Pools（Federated Identities）

> 参照ページ: p.505–506

![Cognito Identity Pools の構成（スライド p.506）](images/10_p506_identity_pools_diagram.png)

| 観点 | 内容 |
|---|---|
| **役割** | 「ユーザー」の ID を取得し、**一時的な AWS 認証情報**を得られるようにする |
| **ユーザーの提供元** | **Cognito User Pools**、サードパーティのログインなど |
| **アクセス方法** | ユーザーは AWS サービスに**直接**、または **API Gateway 経由**でアクセスできる |
| **IAM ポリシー** | 認証情報に適用する IAM ポリシーは **Cognito で定義**する |
| **きめ細かな制御** | **user_id** に基づいて IAM ポリシーをカスタマイズできる |
| **デフォルトの IAM ロール** | **認証済みユーザー**用と**ゲストユーザー**用がある |

## Cognito Identity Pools：DynamoDB の行レベルセキュリティ（Row Level Security in DynamoDB）

> 参照ページ: p.507

![dynamodb:LeadingKeys を使った IAM ポリシーの例（スライド p.507）](images/10_p507_dynamodb_row_level_security.png)
