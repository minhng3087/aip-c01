# AWS CloudTrail

> 参照ページ: p.448–453

## AWS CloudTrail の基本

> 参照ページ: p.448–452

### CloudTrail とは

> 参照ページ: p.448

| 観点 | 内容 |
|---|---|
| **役割** | AWS アカウントの**ガバナンス、コンプライアンス、監査** |
| **有効化** | **デフォルトで有効** |
| **記録するもの** | AWS アカウント内で行われた**イベント / API コールの履歴**。コンソール、SDK、CLI、AWS サービスによるもの |
| **ログの送信先** | **CloudWatch Logs** または **S3** |
| **trail の適用範囲** | **すべてのリージョン（デフォルト）**または **1 つのリージョン** |

- AWS でリソースが**削除された場合は、まず CloudTrail を調査**する

### CloudTrail の構成

> 参照ページ: p.449

![CloudTrail の構成（スライド p.449）](images/06_p449_cloudtrail_diagram.png)

### CloudTrail Events

> 参照ページ: p.450

| 観点 | Management Events | Data Events |
|---|---|---|
| **内容** | AWS アカウントの**リソースに対して実行される操作** | **Amazon S3 のオブジェクトレベル**のアクティビティ、**AWS Lambda 関数の実行**アクティビティ |
| **デフォルトの記録** | **記録される** | **記録されない**（大量の操作になるため） |
| **例** | セキュリティの設定（IAM **AttachRolePolicy**）、データのルーティングルールの設定（Amazon EC2 **CreateSubnet**）、ログ記録の設定（AWS CloudTrail **CreateTrail**） | S3：**GetObject**、**DeleteObject**、**PutObject**。Lambda：**Invoke** API |
| **Read と Write の分離** | できる。**Read Events** はリソースを変更しない、**Write Events** はリソースを変更する可能性がある | Amazon S3 のオブジェクトレベルのアクティビティで分離できる |

- 3 つ目の種類として **CloudTrail Insights Events** がある（次の見出し）

### CloudTrail Insights

> 参照ページ: p.451

![CloudTrail Insights による異常検出の流れ（スライド p.451）](images/06_p451_cloudtrail_insights.png)

| 観点 | 内容 |
|---|---|
| **役割** | 有効にすると、アカウント内の**異常なアクティビティを検出**する |
| **検出の例** | 不正確なリソースプロビジョニング、**サービス上限への到達**、**AWS IAM アクションのバースト**、定期メンテナンスアクティビティの欠落 |
| **ベースライン** | **通常の management events** を分析して作成する |
| **継続的な分析** | **write events** を継続的に分析し、異常なパターンを検出する |
| **異常の通知先** | **CloudTrail コンソール**に表示、**Amazon S3** にイベントを送信、**EventBridge** イベントを生成（自動化のため） |

### イベントの保持期間

> 参照ページ: p.452

![CloudTrail イベントの長期保存と分析（スライド p.452）](images/06_p452_events_retention.png)

- イベントは CloudTrail に **90 日間**保存される
- それ以上保持するには、**S3 に記録し、Athena を使う**

## CloudTrail と生成 AI

> 参照ページ: p.453

| 観点 | 内容 |
|---|---|
| **追跡できるもの** | **Amazon Bedrock へのすべての API コール** |
| **監査証跡** | **どのプロンプトリソースが、いつ、誰によって**使われたか |
| **コンプライアンス** | 多くの場合、**コンプライアンス要件**になる。これらは実際に記録される |
