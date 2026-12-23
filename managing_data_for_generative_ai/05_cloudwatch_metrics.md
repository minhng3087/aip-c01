# CloudWatch メトリクス（CloudWatch Metrics）

> 参照ページ: p.109–110

## Amazon CloudWatch Metrics

> 参照ページ: p.109

- CloudWatch は AWS の**すべてのサービス**のメトリクスを提供する

| 用語 | 内容 |
|---|---|
| **Metric** | 監視する変数（例：CPUUtilization、NetworkIn…） |
| **Namespace** | メトリクスは**名前空間（namespaces）**に属する |
| **Dimension** | メトリクスの属性（例：instance id、environment など）。**1 メトリクスあたり最大 30 個** |
| **Timestamp** | メトリクスは**タイムスタンプ**を持つ |

- メトリクスから **CloudWatch ダッシュボード**を作成できる
- **CloudWatch Custom Metrics** を作成できる（例：RAM）

## CloudWatch Metric Streams

> 参照ページ: p.110

![CloudWatch Metric Streams の構成図（スライド p.110）](images/05_p110_cloudwatch_metric_streams.png)

- CloudWatch メトリクスを、選択した宛先へ**継続的にストリーミング**する
  - **ほぼリアルタイムの配信（near-real-time delivery）**と低レイテンシー
- 宛先：
  - **Amazon Kinesis Data Firehose**（およびその先の宛先）
  - **サードパーティのサービスプロバイダー**：Datadog、Dynatrace、New Relic、Splunk、Sumo Logic…
- **メトリクスをフィルタリング**して、一部だけをストリーミングするオプションがある
