# Amazon RDS と Amazon Aurora

> 参照ページ: p.151–159

## Amazon RDS（Amazon RDS）

> 参照ページ: p.151–153

### Amazon RDS の概要

> 参照ページ: p.151

| 観点 | 内容 |
|---|---|
| **正式名称** | **Relational Database Service** |
| **概要** | **SQL をクエリ言語として使う DB** 向けの**マネージド DB サービス** |
| **できること** | **AWS が管理するデータベース**をクラウド上に作成できる |
| **対応エンジン** | Postgres、MySQL、MariaDB、Oracle、Microsoft SQL Server、IBM DB2、**Aurora**（AWS 独自のデータベース） |

### EC2 上に DB をデプロイする場合と比べた RDS の利点

> 参照ページ: p.152

| 観点 | マネージドサービスである RDS の利点 |
|---|---|
| **プロビジョニング** | OS パッチ適用とあわせて自動化 |
| **バックアップ** | **継続的なバックアップ**と特定のタイムスタンプへの復元（**Point in Time Restore**） |
| **モニタリング** | モニタリングダッシュボード |
| **読み取り性能** | 性能を向上させる **Read replicas** |
| **DR（Disaster Recovery）** | **Multi AZ** 構成 |
| **アップグレード** | **メンテナンスウィンドウ** |
| **スケーリング** | **垂直・水平**のスケーリング機能 |
| **ストレージ** | **EBS** がバックエンド |

- 注意: **インスタンスに SSH することはできない**

### RDS – Storage Auto Scaling

> 参照ページ: p.153

![RDS Storage Auto Scaling：Application、Amazon RDS、Storage（スライド p.153）](images/10_p153_rds_storage_auto_scaling.png)

| 観点 | 内容 |
|---|---|
| **役割** | RDS DB インスタンスの**ストレージを動的に増やす**のに役立つ。ストレージの手動スケーリングを避けられる |
| **動作** | 空きストレージが不足しつつあることを RDS が検知すると、**自動的にスケール**する |
| **必須の設定** | **Maximum Storage Threshold**（DB ストレージの上限）を設定する必要がある |
| **適した用途** | **予測できないワークロード（unpredictable workloads）**のアプリケーション |
| **対応エンジン** | **すべての RDS データベースエンジン** |

- 次の条件を満たすと自動的にストレージを変更：

| 条件 | 内容 |
|---|---|
| **空き容量** | 空きストレージが割り当て済みストレージの **10% 未満** |
| **継続時間** | 低ストレージ状態が**少なくとも 5 分**続く |
| **前回変更からの経過** | 前回の変更から **6 時間**経過している |

## RDS と S3 ドキュメントリポジトリの併用（Amazon RDS with S3 Document Repositories）

> 参照ページ: p.154

### RDS を S3 ドキュメントリポジトリと組み合わせて使う

> 参照ページ: p.154

```mermaid
flowchart LR
    A["Amazon RDS<br/>RAG 用のベクトルストア<br/>構造化データのクエリ"] -->|"返されたデータが参照先を指す"| B["Amazon S3<br/>大きな非構造化データ"]

    classDef storage fill:#3F8624,stroke:#2a5a18,color:#fff
    classDef db fill:#C925D1,stroke:#7d1782,color:#fff
    class A db
    class B storage
```

※ スライドの文章から作成した図（スライドに図はありません）

| 観点 | 内容 |
|---|---|
| **ベクトルストア** | **RDS はベクトルストアとしても使える**。**RDS SQL Server Vector Store** というものがある |
| **よくあるパターン** | **RDS で構造化データをクエリ**し、そのデータが、参照する**大きな非構造化データ**の置き場所として **S3** などを指す |
| **構成例** | **RAG 用のベクトルストアは RDS** がバックエンド。返されるデータは、**S3 内のコンテンツを指す**だけ |
| **スライドに併記のサービス** | Amazon SageMaker（説明なし） |

## Amazon Aurora（Amazon Aurora）

> 参照ページ: p.155–158

### Amazon Aurora の概要

> 参照ページ: p.155

| 観点 | 内容 |
|---|---|
| **技術** | **AWS 独自の技術**（オープンソースではない） |
| **互換性** | **Postgres と MySQL** の両方をサポート。ドライバーは、Aurora が Postgres や MySQL のデータベースであるかのように動作する |
| **性能** | **「AWS クラウドに最適化」**されており、RDS 上の MySQL の **5 倍**、RDS 上の Postgres の **3 倍以上**の性能をうたう |
| **ストレージ** | **10GB 単位**で自動的に拡張、最大 **256 TB** |
| **レプリカ** | **最大 15 個**。レプリケーションは MySQL より高速（**レプリカラグ 10 ms 未満**） |
| **フェイルオーバー** | **瞬時**。**ネイティブで高可用性（HA）** |
| **コスト** | **RDS より高い（20% 増）**が、より効率的 |

### Aurora の高可用性と読み取りスケーリング

> 参照ページ: p.156

![Aurora の高可用性と読み取りスケーリング：3 つの AZ と共有ストレージボリューム（スライド p.156）](images/10_p156_aurora_ha_read_scaling.png)

| 観点 | 内容 |
|---|---|
| **データのコピー** | **3 つの AZ にまたがって 6 つ**保持 |
| **書き込みに必要なコピー** | 6 つのうち **4 つ** |
| **読み取りに必要なコピー** | 6 つのうち **3 つ** |
| **自己修復（self healing）** | **ピアツーピアのレプリケーション**による |
| **ストレージ** | **数百のボリューム**にストライプされる |
| **書き込みの処理** | **1 つの Aurora インスタンス（master）**が受ける |
| **読み取りの処理** | **master + 最大 15 個の Aurora Read Replicas** |
| **master の自動フェイルオーバー** | **30 秒未満** |
| **リージョン間** | **Cross Region Replication** をサポート |

### Aurora DB クラスター

> 参照ページ: p.157

![Aurora DB クラスター：Writer Endpoint / Reader Endpoint、Auto Scaling、共有ストレージボリューム（スライド p.157）](images/10_p157_aurora_db_cluster.png)

| 要素 | 内容 |
|---|---|
| **Writer Endpoint** | master を指す |
| **Reader Endpoint** | 接続の負荷分散（Connection Load Balancing） |
| **共有ストレージボリューム（Shared storage Volume）** | **10G から 256 TB** まで自動拡張 |
| **Auto Scaling** | 対象は **Read Replica（R）** |

### Aurora の機能

> 参照ページ: p.158

| 機能 | 英語表記 |
|---|---|
| 自動フェイルオーバー | Automatic fail-over |
| バックアップとリカバリ | Backup and Recovery |
| 分離とセキュリティ | Isolation and security |
| 業界のコンプライアンス | Industry compliance |
| ボタン一つでのスケーリング | Push-button scaling |
| **ゼロダウンタイムでの自動パッチ適用** | Automated Patching with Zero Downtime |
| 高度なモニタリング | Advanced Monitoring |
| 定期メンテナンス | Routine Maintenance |
| **Backtrack**：バックアップを使わずに**任意の時点にデータを復元** | Backtrack: restore data at any point of time without using backups |

## Amazon Aurora と pgvector 拡張（Amazon Aurora and the pgvector Extension）

> 参照ページ: p.159

### ベクトルストアとしての Amazon Aurora

> 参照ページ: p.159

```mermaid
flowchart TB
    A["Amazon Aurora"] --> B["pgvector extension"]
    B --> C["vector 列型"]
    B --> D["距離計算"]
    B --> F["類似検索"]
    B --> E["SQL 用のベクトル演算子"]

    classDef db fill:#C925D1,stroke:#7d1782,color:#fff
    class A db
```

※ スライドの文章から作成した図（スライドに図はありません）

| pgvector 拡張（extension） | 内容 |
|---|---|
| **列型** | 新しい **「vector」列型**を作成する |
| **距離計算** | **cosine、L2、inner product（内積）**の距離を計算できる |
| **類似検索** | **IVF** などで類似検索ができる（スライドの文が「Can do similarity search with IVF or」で途切れている）【要確認 p.159】 |
| **SQL** | **ベクトル演算子**も追加する。そのため、**複雑なフィルタリングロジック**が必要な場合は **OpenSearch より有利** |

| ベクトルストアとしての Aurora | 内容 |
|---|---|
| **データの保存** | **構造化データとベクトルデータを同じ場所に保存**できる |
| **適した用途** | **構造化データが中心の小〜中規模 RAG システム**に適している場合がある |
| **スライドに併記の名称** | Trusted Language Extensions for PostgreSQL（説明なし） |
