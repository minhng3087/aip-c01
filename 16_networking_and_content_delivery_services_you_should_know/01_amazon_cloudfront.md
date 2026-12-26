# Amazon CloudFront

> 参照ページ: p.627–631

## Amazon CloudFront の基本

> 参照ページ: p.627

![世界中のエッジロケーションと CloudFront（スライド p.627）](images/01_p627_cloudfront_global_edge.png)

| 観点 | 内容 |
|---|---|
| **種類** | コンテンツ配信ネットワーク（**CDN**：Content Delivery Network） |
| **性能** | コンテンツを**エッジでキャッシュ**し、**読み取り性能を向上**させる |
| **ユーザー体験** | 向上させる |
| **拠点** | 世界中に数百の **Points of Presence**（エッジロケーション、キャッシュ） |
| **セキュリティ** | **DDoS 保護**（世界中に分散しているため）。**Shield**、**AWS Web Application Firewall** と統合 |

- 出典（スライド記載）：https://aws.amazon.com/cloudfront/features/?nc=sn&loc=2

## CloudFront のオリジン

> 参照ページ: p.628

| オリジン | 用途・対象 | 補足 |
|---|---|---|
| **S3 bucket** | ファイルを配信し、エッジでキャッシュする。CloudFront 経由で S3 にファイルをアップロードする | **Origin Access Control（OAC）** で保護する |
| **VPC Origin** | **VPC のプライベートサブネット**でホストされているアプリケーション | Application Load Balancer / Network Load Balancer / EC2 インスタンス |
| **Custom Origin（HTTP）** | **S3 website**、任意の**パブリックな HTTP バックエンド** | S3 website は、先にバケットを**静的 S3 ウェブサイトとして有効化する必要がある** |

## CloudFront の全体像

> 参照ページ: p.629

![CloudFront のリクエスト処理（スライド p.629）](images/01_p629_cloudfront_high_level.png)

## S3 をオリジンにする構成

> 参照ページ: p.630

![S3 をオリジンにする CloudFront の構成（スライド p.630）](images/01_p630_cloudfront_s3_origin.png)

## CloudFront と S3 Cross Region Replication の比較

> 参照ページ: p.631

| 観点 | CloudFront | S3 Cross Region Replication |
|---|---|---|
| **範囲・設定** | **グローバルなエッジネットワーク** | レプリケーションしたい**リージョンごとに設定が必須** |
| **ファイルの更新** | **TTL** の間キャッシュされる（たとえば 1 日） | **ほぼリアルタイム**で更新される |
| **読み書き** | – | **読み取り専用** |
| **適した用途** | **どこでも利用できる必要がある静的コンテンツ** | **少数のリージョン**で**低レイテンシー**で利用できる必要がある**動的コンテンツ** |
