# AWS AppConfig

> 参照ページ: p.364–365

## AWS AppConfig の基本

> 参照ページ: p.364

![AppConfig の Config. Sources、Validation、ロールバックの構成（スライド p.364）](images/03_p364_appconfig_architecture.png)

| 観点 | 内容 |
|---|---|
| **役割** | **動的な設定（dynamic configurations）**の構成、検証、デプロイ |
| **コードとの関係** | 設定変更を**コードのデプロイとは独立して**アプリケーションにデプロイする。**アプリケーションの再起動は不要** |
| **用途** | **Feature flags**、アプリケーションのチューニング、許可 / ブロックリストなど |
| **対象アプリケーション** | EC2 インスタンス、Lambda、ECS、EKS など |
| **デプロイ方法** | 設定変更を**段階的に**デプロイし、問題が起きたら**ロールバック**する |

デプロイ前に、次のいずれかで設定変更を検証する。

| 検証方法 | チェックの種類 |
|---|---|
| **JSON Schema** | **構文**チェック（syntactic check） |
| **Lambda Function** | コードを実行して検証する**意味**チェック（semantic check） |

## AppConfig による動的な FM 選択（Dynamic FM Selection）

> 参照ページ: p.365

![AppConfig、Amazon Bedrock、Amazon S3 の連携（スライド p.365）](images/03_p365_appconfig_bedrock.png)

| 観点 | 内容 |
|---|---|
| **位置づけ** | **動的な FM 選択**を実現する方法の 1 つ（possible solution） |
| **モデルの切り替え** | **コード変更は不要**。**feature flags** と **configuration profiles** を使う |
| **設定の保存先** | **S3** に保存することもできる（AppConfig は S3 と統合されている） |
| **ツールとしての用途** | 新しいモデルの**ロールアウト、A/B テスト、ロールバック**に使える |

- 新しいモデルの**ロールアウト、A/B テスト、ロールバック**は、**SageMaker** でもすべて対応できる
- **Bedrock Evaluations** と **CloudWatch Evidently** も A/B テストを管理できる
