# Amazon RDS と Amazon Aurora

> 参照ページ: p.151–159

## Amazon RDS（Amazon RDS）

> 参照ページ: p.151–153

### Amazon RDS の概要

> 参照ページ: p.151

- RDS は **Relational Database Service** の略
- **SQL をクエリ言語として使う DB** 向けの**マネージド DB サービス**
- **AWS が管理するデータベース**をクラウド上に作成できる
- 対応エンジン：
  - Postgres
  - MySQL
  - MariaDB
  - Oracle
  - Microsoft SQL Server
  - IBM DB2
  - **Aurora**（AWS 独自のデータベース）

### EC2 上に DB をデプロイする場合と比べた RDS の利点

> 参照ページ: p.152

- RDS は**マネージドサービス**：
  - プロビジョニングと OS パッチ適用の自動化
  - **継続的なバックアップ**と特定のタイムスタンプへの復元（**Point in Time Restore**）
  - モニタリングダッシュボード
  - 読み取り性能を向上させる **Read replicas**
  - **DR（Disaster Recovery）**のための **Multi AZ** 構成
  - アップグレード用の**メンテナンスウィンドウ**
  - スケーリング機能（**垂直・水平**）
  - ストレージは **EBS** がバックエンド
- **ただし、インスタンスに SSH することはできない**

### RDS – Storage Auto Scaling

> 参照ページ: p.153

![RDS Storage Auto Scaling：Application、Amazon RDS、Storage（スライド p.153）](images/10_p153_rds_storage_auto_scaling.png)

- RDS DB インスタンスの**ストレージを動的に増やせる**
- 空きストレージが不足しそうなことを RDS が検知すると、**自動的にスケール**する
  - ストレージの手動スケーリングを避けられる
- **Maximum Storage Threshold**（DB ストレージの上限）を設定する必要がある
- 次の条件を満たすと自動的にストレージを変更：

| 条件 | 内容 |
|---|---|
| 空き容量 | 空きストレージが割り当て済みストレージの **10% 未満** |
| 継続時間 | 低ストレージ状態が**少なくとも 5 分**続く |
| 前回変更からの経過 | 前回の変更から **6 時間**経過している |

- **予測できないワークロード（unpredictable workloads）**のアプリケーションに有用
- **すべての RDS データベースエンジン**をサポート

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

- **RDS はベクトルストアとしても使える**
  - **RDS SQL Server Vector Store** というものがある
- よくあるパターン：
  - **RDS で構造化データをクエリ**し、その結果が参照する**大きな非構造化データ**は **S3** などを指す
- 構成例：
  - **RAG 用のベクトルストアは RDS** がバックエンド
  - 返されるデータは、**S3 内のコンテンツを指す**だけ

## Amazon Aurora（Amazon Aurora）

> 参照ページ: p.155–158

### Amazon Aurora の概要

> 参照ページ: p.155

- Aurora は **AWS 独自の技術**（オープンソースではない）
- **Postgres と MySQL** の両方が Aurora DB としてサポートされる
  - ドライバーは、Aurora が Postgres や MySQL のデータベースであるかのように動作する
- Aurora は **「AWS クラウドに最適化」**されている

| 項目 | 内容 |
|---|---|
| 性能 | RDS 上の MySQL の **5 倍**、RDS 上の Postgres の **3 倍以上**の性能をうたう |
| ストレージ | **10GB 単位**で自動的に拡張、最大 **256 TB** |
| レプリカ | **最大 15 個**。レプリケーションは MySQL より高速（**レプリカラグ 10 ms 未満**） |
| フェイルオーバー | **瞬時**。**ネイティブで高可用性（HA）** |
| コスト | **RDS より高い（20% 増）**が、より効率的 |

### Aurora の高可用性と読み取りスケーリング

> 参照ページ: p.156

![Aurora の高可用性と読み取りスケーリング：3 つの AZ と共有ストレージボリューム（スライド p.156）](images/10_p156_aurora_ha_read_scaling.png)

- **3 つの AZ にまたがってデータのコピーを 6 つ**保持：
  - 書き込みには 6 つのうち **4 つ**のコピーが必要
  - 読み取りには 6 つのうち **3 つ**のコピーが必要
  - **ピアツーピアのレプリケーションによる自己修復（self healing）**
  - ストレージは**数百のボリューム**にストライプされる
- 書き込みを受けるのは **1 つの Aurora インスタンス（master）**
- master の**自動フェイルオーバーは 30 秒未満**
- **master + 最大 15 個の Aurora Read Replicas** が読み取りを処理
- **Cross Region Replication** をサポート

### Aurora DB クラスター

> 参照ページ: p.157

```mermaid
flowchart TB
    C["client"]
    WE["Writer Endpoint<br/>Pointing to the master"]
    RE["Reader Endpoint<br/>Connection Load Balancing"]
    M["Amazon Aurora<br/>M（master）"]

    subgraph AS["Auto Scaling"]
        R1["Amazon Aurora<br/>R"]
        R2["Amazon Aurora<br/>R"]
        R3["Amazon Aurora<br/>R"]
        R4["Amazon Aurora<br/>R"]
        R5["Amazon Aurora<br/>R"]
    end

    S["Shared storage Volume<br/>Auto Expanding from 10G to 256 TB"]

    C --> WE
    RE --> C
    WE --> M
    R1 --> RE
    R2 --> RE
    R3 --> RE
    R4 --> RE
    R5 --> RE
    M -->|"W"| S
    S -->|"R"| R1
    S -->|"R"| R2
    S -->|"R"| R3
    S -->|"R"| R4
    S -->|"R"| R5

    classDef db fill:#C925D1,stroke:#7d1782,color:#fff
    classDef io fill:#4a86c8,stroke:#1f4e79,color:#fff
    class M,R1,R2,R3,R4,R5 db
    class C io
```

- **Writer Endpoint**：master を指す
- **Reader Endpoint**：**接続の負荷分散（Connection Load Balancing）**を行う
- Read Replica は **Auto Scaling** する
- 共有ストレージボリュームは **10G から 256 TB まで自動拡張**

### Aurora の機能

> 参照ページ: p.158

- 自動フェイルオーバー（Automatic fail-over）
- バックアップとリカバリ（Backup and Recovery）
- 分離とセキュリティ（Isolation and security）
- 業界のコンプライアンス（Industry compliance）
- ボタン一つでのスケーリング（Push-button scaling）
- **ゼロダウンタイムでの自動パッチ適用**（Automated Patching with Zero Downtime）
- 高度なモニタリング（Advanced Monitoring）
- 定期メンテナンス（Routine Maintenance）
- **Backtrack**：バックアップを使わずに**任意の時点にデータを復元**できる

## Amazon Aurora と pgvector 拡張（Amazon Aurora and the pgvector Extension）

> 参照ページ: p.159

### ベクトルストアとしての Amazon Aurora

> 参照ページ: p.159

```mermaid
flowchart LR
    A["Amazon Aurora"] --> B["pgvector extension"]
    B --> C["vector 列型"]
    B --> D["距離計算<br/>cosine / L2 / inner product"]
    B --> E["SQL 用のベクトル演算子"]

    classDef db fill:#C925D1,stroke:#7d1782,color:#fff
    class A db
```

※ スライドの文章から作成した図（スライドに図はありません）

- **pgvector 拡張（extension）**
  - 新しい **「vector」列型**を作成する
  - **cosine、L2、inner product（内積）**の距離を計算できる
  - **IVF** などで類似検索ができる（スライドの文が「Can do similarity search with IVF or」で途切れている）【要確認 p.159】
  - **SQL 用のベクトル演算子**も追加する
    - そのため、**複雑なフィルタリングロジック**が必要な場合は **OpenSearch より有利**
- **構造化データとベクトルデータを同じ場所に保存**できる
- **構造化データが中心の小〜中規模 RAG システム**に適している場合がある
