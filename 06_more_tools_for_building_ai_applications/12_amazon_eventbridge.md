# Amazon EventBridge

> 参照ページ: p.406–410

## Amazon EventBridge の基本

> 参照ページ: p.406

- 旧名称は **CloudWatch Events**
- **Lambda 関数のトリガー**、**SQS / SNS メッセージの送信**などができる

| 種類 | 内容 |
|---|---|
| **Schedule** | **cron ジョブ**（スケジュールされたスクリプト） |
| **Event Pattern** | サービスが何かを行ったことに**反応するイベントルール** |

![Schedule の例（スライド p.406）](images/12_p406_schedule_example.png)

![Event Pattern の例（スライド p.406）](images/12_p406_event_pattern_example.png)

## EventBridge Rules

> 参照ページ: p.407

![EventBridge Rules のソースと送信先の例（スライド p.407）](images/12_p407_eventbridge_rules.png)

## Event Bus

> 参照ページ: p.408

![Default、Partner、Custom の Event Bus（スライド p.408）](images/12_p408_event_buses.png)

| 観点 | 内容 |
|---|---|
| **他アカウントからのアクセス** | **リソースベースポリシー**を使って、他の AWS アカウントから Event Bus にアクセスできる |
| **アーカイブ** | Event Bus に送られたイベントを**アーカイブ**できる（すべて / フィルター、無期限または期間を設定） |
| **リプレイ** | アーカイブしたイベントを**リプレイ**できる |

## Schema Registry

> 参照ページ: p.409

![Schema Registry の画面（スライド p.409）](images/12_p409_schema_registry.png)

| 観点 | 内容 |
|---|---|
| **スキーマの推論** | EventBridge は Event Bus 内のイベントを分析し、**スキーマを推論**できる |
| **コード生成** | **Schema Registry** により、Event Bus のデータ構造を**事前に把握した**アプリケーション用コードを生成できる |
| **バージョン管理** | スキーマは**バージョン管理**できる |

## リソースベースポリシー（Resource-based Policy）

> 参照ページ: p.410

![別の AWS アカウントからのイベントを許可するポリシーと構成（スライド p.410）](images/12_p410_resource_based_policy.png)

| 観点 | 内容 |
|---|---|
| **役割** | **特定の Event Bus** の権限を管理する |
| **例** | 別の AWS アカウントまたは AWS リージョンからのイベントを許可 / 拒否する |
| **ユースケース** | **AWS Organization** のすべてのイベントを、**1 つの AWS アカウントまたは AWS リージョンに集約**する |
