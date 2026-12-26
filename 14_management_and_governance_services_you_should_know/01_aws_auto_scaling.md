# AWS Auto Scaling

> 参照ページ: p.606–607

## AWS Auto Scaling の対象リソース

> 参照ページ: p.606

- AWS の**スケーラブルなリソース**に対する auto scaling の**基盤（backbone）となるサービス**

| 対象リソース | スケーリングの内容 |
|---|---|
| **Amazon EC2 Auto Scaling groups** | EC2 インスタンスを起動または終了する |
| **Amazon EC2 Spot Fleet requests** | Spot Fleet request からインスタンスを起動または終了する。または、**価格や容量の理由で中断された**インスタンスを自動的に置き換える |
| **Amazon ECS** | ECS サービスの **desired count** を増減する |
| **Amazon DynamoDB**（テーブルまたは global secondary index） | **WCU** と **RCU** |
| **Amazon Aurora** | **Dynamic Read Replicas Auto Scaling** |

## Scaling Plans

> 参照ページ: p.607

![Dynamic scaling と Predictive scaling（スライド p.607）](images/01_p607_scaling_plans.png)

| 観点 | Dynamic scaling | Predictive scaling |
|---|---|---|
| **動作** | **target tracking scaling policy** を作成する | 負荷を**継続的に予測**し、**事前に**スケーリングをスケジュールする |

Dynamic scaling の最適化戦略：

| 戦略 | リソース使用率の目標 |
|---|---|
| **可用性を最適化**（Optimize for availability） | **40%** |
| **可用性とコストのバランス**（Balance availability and cost） | **50%** |
| **コストを最適化**（Optimize for cost） | **70%** |
| **Custom** | メトリクスと目標値を自分で選ぶ |

- Dynamic scaling のオプション：**scale-in の無効化**、**cooldown period**、**warmup time**（ASG 用）
- 出典（スライド記載）：https://docs.aws.amazon.com/autoscaling/plans/userguide/how-it-works.html
