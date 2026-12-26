# Amazon ECS

> 参照ページ: p.554–559

## AWS での Docker コンテナ管理

> 参照ページ: p.554

| サービス | 内容 |
|---|---|
| **Amazon ECS**（Elastic Container Service） | **Amazon 独自**のコンテナプラットフォーム |
| **Amazon EKS**（Elastic Kubernetes Service） | Amazon の**マネージド Kubernetes**（オープンソース） |
| **AWS Fargate** | **Amazon 独自のサーバーレス**コンテナプラットフォーム。**ECS と EKS の両方**で動作する |
| **Amazon ECR** | **コンテナイメージ**の保存 |

## 起動タイプ（EC2 と Fargate）

> 参照ページ: p.555–556

- AWS で Docker コンテナを起動する = **ECS Cluster** 上で **ECS Task** を起動する

| 観点 | EC2 Launch Type | Fargate Launch Type |
|---|---|---|
| **インフラの管理** | **EC2 インスタンスのプロビジョニングと保守が必須** | **プロビジョニング不要**（管理する EC2 インスタンスがない）。すべて**サーバーレス** |
| **利用者が行うこと** | 各 EC2 インスタンスで **ECS Agent** を動かし、ECS Cluster に登録することが必須 | **task definition** を作成するだけ |
| **AWS が行うこと** | コンテナの起動・停止 | 必要な **CPU / RAM** に基づいて ECS Task を実行 |
| **スケーリング** | – | **タスク数を増やすだけ**でシンプル（EC2 インスタンスは不要） |

### EC2 Launch Type の構成

> 参照ページ: p.555

![EC2 Launch Type の構成（スライド p.555）](images/02_p555_ecs_ec2_launch_type.png)

### Fargate Launch Type の構成

> 参照ページ: p.556

![Fargate Launch Type の構成（スライド p.556）](images/02_p556_ecs_fargate_launch_type.png)

## ECS の IAM Role

> 参照ページ: p.557

![EC2 Instance Profile と ECS Task Role（スライド p.557）](images/02_p557_ecs_iam_roles.png)

| 観点 | EC2 Instance Profile | ECS Task Role |
|---|---|---|
| **対象** | **EC2 Launch Type のみ** | – |
| **使う主体** | **ECS agent** | 各タスク（**タスクごとに特定のロール**を持たせられる） |
| **用途** | ECS サービスへの API 呼び出し、**CloudWatch Logs** へのコンテナログ送信、**ECR** からの Docker イメージの取得、**Secrets Manager** または **SSM Parameter Store** の機密データの参照 | 実行する ECS Service ごとに**異なるロール**を使う |
| **定義場所** | – | **task definition** |

## ロードバランサーとの統合

> 参照ページ: p.558

![Application Load Balancer と ECS Cluster の構成（スライド p.558）](images/02_p558_ecs_load_balancer.png)

| ロードバランサー | サポートと推奨 |
|---|---|
| **Application Load Balancer** | サポートあり。**ほとんどのユースケース**に対応 |
| **Network Load Balancer** | **高スループット / 高パフォーマンス**のユースケース、または **AWS Private Link** と組み合わせる場合に**のみ**推奨 |
| **Classic Load Balancer** | サポートはあるが**非推奨**（高度な機能がなく、**Fargate も使えない**） |

## データボリューム（EFS）

> 参照ページ: p.559

![ECS タスクへの Amazon EFS のマウント（スライド p.559）](images/02_p559_ecs_efs_volumes.png)

| 観点 | 内容 |
|---|---|
| **仕組み** | **EFS** ファイルシステムを ECS タスクにマウントする |
| **対応する起動タイプ** | **EC2 と Fargate の両方** |
| **データ共有** | **どの AZ のタスクも**、EFS ファイルシステム内の同じデータを共有する |
| **サーバーレス構成** | **Fargate + EFS = サーバーレス** |
| **ユースケース** | コンテナ用の**永続的なマルチ AZ 共有ストレージ** |

- 注意: **Amazon S3 はファイルシステムとしてマウントできない**
