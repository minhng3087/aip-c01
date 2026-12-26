# Amazon EKS

> 参照ページ: p.560–563

## Amazon EKS の概要

> 参照ページ: p.560

| 観点 | 内容 |
|---|---|
| **正式名称** | Amazon **Elastic Kubernetes Service** |
| **役割** | AWS 上で**マネージド Kubernetes クラスター**を起動する方法 |
| **Kubernetes とは** | コンテナ化された（通常は Docker の）アプリケーションの自動デプロイ、スケーリング、管理を行う**オープンソース**のシステム |
| **ECS との関係** | ECS の**代替**。目的は似ているが **API が異なる** |
| **起動先** | worker node をデプロイするなら **EC2**、サーバーレスコンテナをデプロイするなら **Fargate** |
| **ユースケース** | すでに**オンプレミスや他のクラウドで Kubernetes を使っている**企業が、Kubernetes を使って AWS に移行したい場合 |
| **移植性** | Kubernetes は**クラウドに依存しない**（cloud-agnostic。Azure、GCP など、どのクラウドでも使える） |
| **複数リージョン** | **リージョンごとに 1 つの EKS クラスター**をデプロイする |
| **ログとメトリクス** | **CloudWatch Container Insights** で収集する |

## Amazon EKS の構成図

> 参照ページ: p.561

![Amazon EKS の構成図（スライド p.561）](images/03_p561_eks_diagram.png)

## ノードの種類

> 参照ページ: p.562

| 観点 | Managed Node Groups | Self-Managed Nodes | AWS Fargate |
|---|---|---|---|
| **ノードの作成・管理** | **EKS が**ノード（EC2 インスタンス）を作成・管理する | **利用者が**作成し、EKS クラスターに登録する | **管理するノードなし**、**メンテナンス不要** |
| **ASG** | ノードは **EKS が管理する ASG** に属する | ノードは ASG で管理される | – |
| **AMI** | – | ビルド済み AMI の **Amazon EKS Optimized AMI** を使える | – |
| **購入オプション** | On-Demand または Spot Instances | On-Demand または Spot Instances | – |

## データボリューム

> 参照ページ: p.563

| 観点 | 内容 |
|---|---|
| **必要な設定** | EKS クラスターで **StorageClass** マニフェストを指定する必要がある |
| **ドライバー** | **Container Storage Interface（CSI）** 準拠のドライバーを利用する |
| **対応ストレージ** | **Amazon EBS**、**Amazon EFS**（**Fargate で使える**）、**Amazon FSx for Lustre**、**Amazon FSx for NetApp ONTAP** |
