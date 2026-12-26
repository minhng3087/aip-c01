# Amazon MSK（Amazon Managed Streaming for Apache Kafka）

> 参照ページ: p.545–548

## Amazon MSK とは

> 参照ページ: p.545

- **Amazon Kinesis の代替**となるサービス

| 観点 | 内容 |
|---|---|
| **役割** | AWS 上の**フルマネージド Apache Kafka** |
| **クラスターの操作** | 作成、更新、削除ができる |
| **ノードの管理** | **Kafka ブローカーノード**と **Zookeeper ノード**を MSK が作成し、管理する |
| **デプロイ** | MSK クラスターを**自分の VPC** に、**マルチ AZ**（高可用性のために**最大 3 つ**）でデプロイする |
| **復旧** | 一般的な Apache Kafka の障害から**自動的に復旧**する |
| **データの保存** | **EBS ボリューム**に、**好きなだけ長く**（for as long as you want）保存できる |

### MSK Serverless

> 参照ページ: p.545

| 観点 | 内容 |
|---|---|
| **役割** | **キャパシティを管理せずに** MSK 上で Apache Kafka を実行する |
| **スケーリング** | MSK がリソースを**自動的にプロビジョニング**し、**コンピューティングとストレージをスケール**する |

## Apache Kafka の全体像（Apache Kafka at a high level）

> 参照ページ: p.546

![Apache Kafka の全体像（スライド p.546）](images/05_p546_kafka_high_level.png)

## Kinesis Data Streams と Amazon MSK の比較

> 参照ページ: p.547

| 観点 | **Kinesis Data Streams** | **Amazon MSK** |
|---|---|---|
| **メッセージサイズ** | **1 MB が上限** | **デフォルトは 1 MB**。より大きく設定できる（例：**10 MB**） |
| **構成** | **Shards を持つ Data Streams**（Data Streams with Shards） | **Partitions を持つ Kafka Topics**（Kafka Topics with Partitions） |
| **増減** | **シャード（Shard）の分割（Splitting）と結合（Merging）** | トピックへの **Partition の追加のみ** |
| **転送中の暗号化** | **TLS** | **PLAINTEXT または TLS** |
| **保管時の暗号化** | **KMS** | **KMS** |

## Amazon MSK のコンシューマー（Amazon MSK Consumers）

> 参照ページ: p.548

![Amazon MSK のコンシューマー（スライド p.548）](images/05_p548_msk_consumers.png)
