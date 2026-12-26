# Elastic Load Balancing

> 参照ページ: p.632–635

## ロードバランシングとは

> 参照ページ: p.632

![ロードバランサーによるトラフィックの転送（スライド p.632）](images/02_p632_load_balancing.png)

- ロードバランサーは、インターネットのトラフィックを**下流の複数のサーバー（EC2 インスタンス）に転送**するサーバー

## ロードバランサーを使う理由

> 参照ページ: p.633

| 観点 | 内容 |
|---|---|
| **負荷分散** | 負荷を**下流の複数のインスタンスに分散**する |
| **アクセスポイント** | アプリケーションへの**単一のアクセスポイント（DNS）** を公開する |
| **障害への対応** | 下流のインスタンスの障害を**シームレスに処理**する |
| **ヘルスチェック** | インスタンスに対して**定期的にヘルスチェック**を行う |
| **SSL termination** | ウェブサイトに **SSL termination（HTTPS）** を提供する |
| **可用性** | **ゾーンをまたぐ高可用性** |

## Elastic Load Balancer を使う理由

> 参照ページ: p.634

| 観点 | ELB（Elastic Load Balancer） | 自前のロードバランサー |
|---|---|---|
| **管理** | **マネージドロードバランサー**。AWS が動作を保証し、**アップグレード、メンテナンス、高可用性**を担当する | 自分で行う**手間がはるかに大きい**（メンテナンス、統合） |
| **コスト** | – | ELB より**構築費用は安い** |
| **設定項目** | AWS が提供する設定項目は**少数のみ** | – |

AWS が提供する 4 種類のロードバランサー：

| 種類 | レイヤー | 特徴 |
|---|---|---|
| **Application Load Balancer** | **Layer 7** | **HTTP / HTTPS のみ** |
| **Network Load Balancer** | **Layer 4** | **超高性能**、**TCP** に対応 |
| **Gateway Load Balancer** | **Layer 3** | – |
| **Classic Load Balancer** | Layer 4 と 7 | **2023 年に廃止**（retired） |

## ALB・NLB・GWLB の比較

> 参照ページ: p.635

![ALB・NLB・GWLB の比較（スライド p.635）](images/02_p635_alb_nlb_gwlb.png)

| 観点 | Application Load Balancer | Network Load Balancer | Gateway Load Balancer |
|---|---|---|---|
| **プロトコル** | **HTTP / HTTPS / gRPC**（Layer 7） | **TCP / UDP**（Layer 4） | IP パケット上の **GENEVE プロトコル**（Layer 3） |
| **主な機能** | **HTTP ルーティング**機能 | **高性能**：毎秒数百万リクエスト | EC2 インスタンス上で**自分が管理するファイアウォールにトラフィックをルーティング**する。**侵入検知** |
| **アドレス** | **静的 DNS（URL）** | Elastic IP による**静的 IP** | – |

- 注意: gRPC は p.635 にのみ記載がある（p.634 の ALB は「HTTP / HTTPS only」）
