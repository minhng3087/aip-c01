# Amazon CloudWatch（Logs・Alarms・生成 AI の監視・RUM）

> 参照ページ: p.434–447

## CloudWatch Logs

> 参照ページ: p.434–439

### CloudWatch Logs の基本

> 参照ページ: p.434

| 観点 | 内容 |
|---|---|
| **Log groups** | 任意の名前。通常は**アプリケーション**を表す |
| **Log stream** | アプリケーション内のインスタンス / ログファイル / コンテナ |
| **有効期限ポリシー** | 定義できる（無期限、1 日〜10 年など） |
| **ログの送信先** | **Amazon S3（エクスポート）、Kinesis Data Streams、Kinesis Data Firehose、AWS Lambda、OpenSearch** |
| **暗号化** | **デフォルトで暗号化**される。独自のキーによる **KMS ベースの暗号化**も設定できる |

### ログのソース

> 参照ページ: p.435

| ソース | 内容 |
|---|---|
| **SDK、CloudWatch Logs Agent、CloudWatch Unified Agent** | – |
| **Elastic Beanstalk** | アプリケーションからのログ収集 |
| **ECS** | コンテナからの収集 |
| **AWS Lambda** | 関数ログからの収集 |
| **VPC Flow Logs** | VPC 固有のログ |
| **API Gateway** | – |
| **CloudTrail** | **フィルター**に基づく |
| **Route53** | **DNS クエリ**のログ |

### CloudWatch Logs Insights

> 参照ページ: p.436–437

![CloudWatch Logs Insights の画面（スライド p.436）](images/05_p436_logs_insights_console.png)

- 出典：https://mng.workshop.aws/operations-2022/detect/cwlogs.html

![CloudWatch Logs Insights の Sample queries（スライド p.437）](images/05_p437_logs_insights_sample_queries.png)

| 観点 | 内容 |
|---|---|
| **役割** | CloudWatch Logs に保存されたログデータの**検索と分析** |
| **例** | ログ内の特定の IP の検索、ログ内の「ERROR」の出現回数のカウントなど |
| **クエリ言語** | 専用のクエリ言語を提供する。AWS サービスと JSON ログイベントから**フィールドを自動検出**する |
| **クエリでできること** | フィールドの取得、条件によるフィルター、集計統計の計算、イベントの並べ替え、イベント数の制限など |
| **保存** | クエリを保存し、**CloudWatch Dashboards** に追加できる |
| **対象** | **異なる AWS アカウント**にある**複数の Log Groups** をクエリできる |

- 注意: **クエリエンジン**であり、**リアルタイムエンジンではない**

### S3 へのエクスポート

> 参照ページ: p.438

![CloudWatch Logs から Amazon S3 へのエクスポート（スライド p.438）](images/05_p438_logs_s3_export.png)

| 項目 | 内容 |
|---|---|
| **所要時間** | ログデータがエクスポート可能になるまで**最大 12 時間**かかることがある |
| **API コール** | **CreateExportTask** |

- 注意: **ニアリアルタイムでもリアルタイムでもない**。その場合は代わりに **Logs Subscriptions** を使う

### CloudWatch Logs Subscriptions

> 参照ページ: p.439

![CloudWatch Logs Subscriptions の構成（スライド p.439）](images/05_p439_logs_subscriptions.png)

| 観点 | 内容 |
|---|---|
| **役割** | 処理と分析のために、CloudWatch Logs から**リアルタイムのログイベント**を取得する |
| **送信先** | **Kinesis Data Streams、Kinesis Data Firehose、Lambda** |
| **Subscription Filter** | 送信先に配信するログイベントを**フィルター**する |

## CloudWatch Alarms

> 参照ページ: p.440–444

### CloudWatch Alarms の基本

> 参照ページ: p.440

| 観点 | 内容 |
|---|---|
| **役割** | **任意のメトリクス**に対して通知をトリガーする |
| **オプション** | sampling、%、max、min など |
| **アラームの状態** | **OK**、**INSUFFICIENT_DATA**、**ALARM** |
| **Period** | メトリクスを評価する時間の長さ（秒） |
| **高解像度カスタムメトリクスの Period** | **10 秒、30 秒、または 60 秒の倍数** |

### アラームのターゲット

> 参照ページ: p.441

| ターゲット | アクション |
|---|---|
| **Amazon EC2** | インスタンスの**停止（Stop）、終了（Terminate）、再起動（Reboot）、復旧（Recover）** |
| **EC2 Auto Scaling** | **Auto Scaling アクション**をトリガーする |
| **Amazon SNS** | 通知を送信する（そこから**ほぼ何でも**できる） |

### Composite Alarms

> 参照ページ: p.442

![CPU と IOPS を監視する Composite Alarm（スライド p.442）](images/05_p442_composite_alarm.png)

| 観点 | CloudWatch Alarms | Composite Alarms |
|---|---|---|
| **監視対象** | **1 つのメトリクス** | **他の複数のアラームの状態** |
| **条件** | – | **AND** と **OR** |
| **メリット** | – | 複雑な複合アラームを作成し、「**アラームノイズ**」を減らすのに役立つ |

### EC2 インスタンスの復旧（EC2 Instance Recovery）

> 参照ページ: p.443

![StatusCheckFailed_System による EC2 Instance Recovery（スライド p.443）](images/05_p443_ec2_instance_recovery.png)

| Status Check | 確認対象 |
|---|---|
| **Instance status** | **EC2 の VM** |
| **System status** | **基盤となるハードウェア** |
| **Attached EBS status** | **アタッチされた EBS ボリューム** |

- **復旧後も同じ**もの：プライベート IP、パブリック IP、Elastic IP、メタデータ、プレイスメントグループ

### 知っておきたいポイント

> 参照ページ: p.444

![Metric Filter に基づくアラームの構成（スライド p.444）](images/05_p444_metric_filter_alarm.png)

- アラームは **CloudWatch Logs Metrics Filters** に基づいて作成できる
- アラームと通知をテストするには、**CLI** でアラームの状態を ALARM に設定する

```bash
aws cloudwatch set-alarm-state --alarm-name "myalarm" --state-value ALARM --state-reason "testing purposes"
```

## CloudWatch と生成 AI の監視

> 参照ページ: p.445–446

### CloudWatch と生成 AI

> 参照ページ: p.445

| 用途 | 内容 |
|---|---|
| **プロンプトの回帰（prompt regression）テスト** | – |
| **CloudWatch Logs** | **プロンプトの入力とモデルのレスポンス**。監視とトラブルシューティングの**基礎**になる |
| **KPI の監視** | **プロンプトの有効性 / レスポンスの品質**、**レイテンシー**、**エラー率** |

### その他の監視対象

> 参照ページ: p.446

| 監視対象 | 内容 |
|---|---|
| **基盤モデルとのやり取りのトレース** | – |
| **ビジネスインパクトの指標** | – |
| **プロンプトの有効性** | – |
| **ハルシネーション率** | – |
| **異常検出** | **トークンのバーストパターン**、**レスポンスドリフト** |
| **Bedrock model invocation logs** | – |
| **コストの異常検出（Cost anomaly detection）** | – |

## CloudWatch RUM（Real User Monitoring）

> 参照ページ: p.447

| 観点 | 内容 |
|---|---|
| **主な用途** | 主に**モバイルアプリ（iOS または Android）**のテスト |
| **測定対象** | **実際のユーザーセッション**における、ページの読み込み時間、エラー、アプリの起動時間など |
| **統合** | **Application Signals** と統合され、結果を **X-Ray traces** で確認できる |
| **生成 AI との関係** | **モバイル生成 AI アプリ**のエンドツーエンドのパフォーマンス測定に関係する |
