# Amazon OpenSearch Service

> 参照ページ: p.120–144

## Amazon OpenSearch Service 入門（Introducing Amazon OpenSearch Service）

> 参照ページ: p.120–129

- スライドの副題：**ペタバイト規模の分析とレポーティング**（Petabyte-scale analysis and reporting）（p.120）

### OpenSearch とは

> 参照ページ: p.121

- **Elasticsearch と Kibana のフォーク**
- 検索エンジン（search engine）
- 分析ツール（analysis tool）
- 可視化ツール（**Dashboards = Kibana**）
- データパイプライン（data pipeline）
  - **Kinesis が Beats と LogStash の代わり**を担う
- **水平スケール可能**（horizontally scalable）

### Dashboards とは

> 参照ページ: p.122

![OpenSearch Dashboards の画面例（スライド p.122）](images/08_p122_dashboards_screen.png)

- スライドは Dashboards の画面例（スクリーンショット）のみ
  - 地図上のプロット、時系列の棒グラフ（Apache2 response codes over time）、円グラフ（response codes of top URLs、operating systems、browsers）などが表示されている
  - 左メニューには **Timelion、Machine Learning、Graph、Dev Tools、Monitoring、Management** が並んでいる

### OpenSearch の用途

> 参照ページ: p.123

- 全文検索（full-text search）
- ログ分析（log analytics）
- アプリケーション監視（application monitoring）
- セキュリティ分析（security analytics）
- クリックストリーム分析（clickstream analytics）

### OpenSearch の概念

> 参照ページ: p.124

| 概念 | 説明 |
|---|---|
| **documents** | 検索対象そのもの。テキストに限らず、**構造化された JSON データ**なら何でもよい。各ドキュメントは**一意の ID** と type を持つ |
| **types** | 同じ種類のもの（ログエントリ、百科事典の記事など）を表すドキュメントが共有する**スキーマとマッピング**を定義する |
| **indices** | 複数 type からなるドキュメント群全体への検索を担う。**転置インデックス（inverted indices）**を含み、中身全体を一度に検索できる |

- 注意：スライドでは **types に赤い×印**が付けられている

### インデックスはシャードに分割される

> 参照ページ: p.125

```mermaid
flowchart TB
    subgraph IDX["インデックス: Shakespeare"]
        S1[("シャード 1")]
        S2[("シャード 2")]
        S3[("シャード 3")]
        S4["..."]
    end
```

- ドキュメントは**ハッシュ**によって特定のシャードに割り当てられる
- 各シャードは**クラスター内の別々のノード**に配置されることがある
- 各シャードは、それ自体が**独立した Lucene インデックス**

### 冗長性（Redundancy）

> 参照ページ: p.126

```mermaid
flowchart TB
    subgraph N1["Node 1"]
        P1[("Primary 1")]
        R0a[("Replica 0")]
    end
    subgraph N2["Node 2"]
        R0b[("Replica 0")]
        R1a[("Replica 1")]
    end
    subgraph N3["Node 3"]
        P0[("Primary 0")]
        R1b[("Replica 1")]
    end
    P0 --> R0a
    P0 --> R0b
    P1 --> R1a
    P1 --> R1b
```

- この例のインデックスは **プライマリシャード 2 つ**と**レプリカ 2 つ**を持つ
- アプリケーションは**ノード間でリクエストをラウンドロビン**すべき
- **書き込み**リクエスト：**プライマリシャード**にルーティングされ、その後レプリケートされる
- **読み取り**リクエスト：**プライマリまたは任意のレプリカ**にルーティングされる

### Amazon OpenSearch Service（マネージド）

> 参照ページ: p.127

| 項目 | 内容 |
|---|---|
| 管理形態 | **フルマネージド（ただしサーバーレスではない）**。現在は別途**サーバーレスのオプション**もある |
| スケーリング | **ダウンタイムなし**でスケールアップ／ダウン可能。ただし**自動ではない** |
| 料金 | 使った分だけ支払い（**インスタンス時間、ストレージ、データ転送**） |
| ネットワーク | ネットワーク分離（network isolation） |

- AWS との統合：
  - **S3 バケット**（Lambda 経由で Kinesis へ）
  - **Kinesis Data Streams**
  - **DynamoDB Streams**
  - **CloudWatch / CloudTrail**
  - **Zone awareness**

### Amazon OpenSearch のオプション

> 参照ページ: p.128

- **専用マスターノード（Dedicated master node）**
  - 台数とインスタンスタイプを選択できる
- **「ドメイン（Domains）」**
- **S3 へのスナップショット**
- **Zone Awareness**

### Cold / warm / UltraWarm / hot ストレージ

> 参照ページ: p.129

```mermaid
flowchart LR
    H["hot<br/>インスタンスストア / EBS"] --> W["UltraWarm<br/>S3 + キャッシュ"] --> C["cold<br/>S3"]
```

※ スライドの文章から作成した図（スライドに図はありません）。矢印は「ストレージタイプ間でデータを移行できる」ことを示す

| ストレージ | 基盤 | 特徴 | 条件・注意 |
|---|---|---|---|
| **hot** | インスタンスストアまたは **EBS** ボリューム | 標準のデータノードが使用。**最速の性能** | - |
| **UltraWarm（warm）** | **S3 + キャッシュ** | 書き込みの少ないインデックス（**ログデータ / イミュータブルなデータ**）に最適。性能は落ちるが**コストは大幅に低い** | **専用マスターノードが必須** |
| **cold** | **S3** | さらに安価。「**古いデータに対する定期的な調査やフォレンジック分析**」向け | **専用マスター**と **UltraWarm の有効化**が必須。データノードの **T2 / T3 インスタンスタイプとは非互換**。fine-grained access control を使う場合、OpenSearch Dashboards でユーザーを **cold_manager ロール**にマッピングする必要あり |

- データは異なるストレージタイプ間で**移行できる**

## OpenSearch のインデックス管理と安定性設計（OpenSearch Index Management and Designing for Stability）

> 参照ページ: p.130–136

### Index State Management（ISM）

> 参照ページ: p.130

```mermaid
flowchart LR
    H["hot"] --> W["UltraWarm"] --> C["cold"]
```

※ スライドの文章から作成した図（スライドに図はありません）。ISM の例「時間の経過とともに hot -> UltraWarm -> cold ストレージへ移動」を図にしたもの

- **インデックス管理ポリシーを自動化**する
- 例：
  - 一定期間後に**古いインデックスを削除**
  - 一定期間後にインデックスを**読み取り専用（read only）状態**に移行
  - 時間の経過とともに **hot -> UltraWarm -> cold ストレージ**へ移動
  - 時間の経過とともに**レプリカ数を削減**
  - **インデックスのスナップショット**を自動化
- ISM ポリシーは **30〜48 分ごと**に実行される
  - 一斉に実行されないよう**ランダムなジッター（random jitter）**が入る
- 完了時に**通知を送る**こともできる

### その他のインデックス管理

> 参照ページ: p.131

| 機能 | 目的 | 内容 |
|---|---|---|
| **Index rollups** | **ストレージコストの削減** | 古いデータを定期的に**要約したインデックスにまとめる**。新しいインデックスはフィールドが少なく、時間バケットが粗くなる場合がある |
| **Index transforms** | データを**別の観点で分析**するための**異なるビュー**を作る | rollups に似ている。**グルーピングと集計（aggregations）** |

### クロスクラスターレプリケーション（Cross-cluster replication）

> 参照ページ: p.132

```mermaid
flowchart LR
    L["leader インデックス"] -->|"follower が pull"| F["follower インデックス"]
```

※ スライドの文章から作成した図（スライドに図はありません）

- **ドメインをまたいで**インデックス / マッピング / メタデータを**レプリケート**する
- 障害時の**高可用性**を確保する
- データを**地理的に**レプリケートし、**レイテンシを改善**する
- **「follower」インデックスが「leader」インデックスからデータを pull** する
- **fine-grained access control** と **node-to-node encryption** が必須
- **「Remote Reindex」**：あるクラスターから別のクラスターへ、**オンデマンドで**インデックスをコピーできる

### OpenSearch の安定性

> 参照ページ: p.133

- **専用マスターノードは 3 台**がベスト
  - **「スプリットブレイン（split brain）」を回避**できる
- **ディスク容量を使い切らない**こと
  - 最小ストレージ要件はおおよそ次のとおり：

```text
Source Data * (1 + Number of Replicas) * 1.45
```

- **シャード数の決め方**：

```text
(source data + room to grow) * (1 + indexing overhead) / desired shard size
```

- まれに、**ノードあたりのシャード数を制限**する必要がある場合もある
  - 通常は先に**ディスク容量が不足**する
- **インスタンスタイプの選び方**
  - **最低 3 ノード**
  - 主に**ストレージ要件**で決まる
  - 例：m6g.large.search、i3.4xlarge.search、i3.16xlarge.search

### Amazon OpenSearch のセキュリティ

> 参照ページ: p.134

- リソースベースのポリシー（Resource-based policies）
- アイデンティティベースのポリシー（Identity-based policies）
- IP ベースのポリシー（IP-based policies）
- **リクエスト署名（Request signing）**
- **VPC**
- **Cognito**

### Dashboards の保護（Securing Dashboards）

> 参照ページ: p.135

![Dashboards の保護：リバースプロキシ経由のアクセス構成（スライド p.135）](images/08_p135_securing_dashboards.png)

- **AWS Cloud** 内の **VPC** → **Subnet** に **Reverse proxy** を配置し、**Amazon Elasticsearch Service** へ転送する
- **On-Premise** の **Client** → Reverse proxy、Reverse proxy → On-Premise の **Active Directory**

- **Cognito**
- **外部から VPC 内に入るのは難しい**ため、次のような方法がある：
  - **EC2 上の Nginx リバースプロキシ**で ES ドメインへ転送
  - **ポート 5601 への SSH トンネル**
  - **VPC Direct Connect**
  - **VPN**

### Amazon OpenSearch のアンチパターン

> 参照ページ: p.136

| アンチパターン | 理由 | より適したサービス |
|---|---|---|
| **OLTP** | トランザクションがない | **RDS または DynamoDB** |
| **アドホックなデータクエリ** | - | **Athena** |

- OpenSearch は**主に検索と分析のためのもの**であることを覚えておく

## Amazon OpenSearch Service のパフォーマンス（Amazon OpenSearch Service Performance）

> 参照ページ: p.137

### Amazon OpenSearch のパフォーマンス

> 参照ページ: p.137

```mermaid
flowchart LR
    A["ノード間のシャード割り当てが不均衡"] --> M["JVM のメモリ圧迫<br/>JVMMemoryPressure エラー"]
    B["クラスター内のシャードが多すぎる"] --> M
    M --> F1["シャード数を減らす"]
    M --> F2["古い / 未使用のインデックスを削除"]
```

※ スライドの文章から作成した図（スライドに図はありません）

- 次の場合、**JVM のメモリ圧迫（memory pressure）**が発生しうる：
  - ノード間で**シャードの割り当てが不均衡**
  - クラスター内の**シャードが多すぎる**
- **JVMMemoryPressure エラー**が出る場合、**シャード数を減らす**と性能が向上することがある
- **古いインデックスや未使用のインデックスを削除**する

## Amazon OpenSearch Serverless（Amazon OpenSearch Serverless）

> 参照ページ: p.138

### Amazon OpenSearch Serverless

> 参照ページ: p.138

```mermaid
flowchart TB
    S["Amazon OpenSearch Serverless"] --> C["collections<br/>search または time series"]
    S --> K["KMS キーで常に暗号化"]
    S --> P["Data access policies / security policies"]
    S --> O["容量は OCU で計測"]

    classDef db fill:#C925D1,stroke:#7d1782,color:#fff
    class S db
```

※ スライドの文章から作成した図（スライドに図はありません）

- **オンデマンドのオートスケーリング**
- プロビジョニングされた**ドメイン**ではなく、**「collections」**を対象に動作する
  - collection のタイプは **「search」または「time series」**
- **常に自分の KMS キーで暗号化**される
- **Data access policies**
- **保管時の暗号化（encryption at rest）は必須**
- 多数の collection にまたがって**セキュリティポリシー**を設定できる
- 容量は **OpenSearch Compute Units（OCU）**で計測される
  - **上限は設定可能**。**下限は常にインデックス用 2、検索用 2**

## ベクトルストアとしての OpenSearch の利用とチューニング（Using and Tuning OpenSearch as a Vector Store）

> 参照ページ: p.139–144

### ベクトルストアとしての OpenSearch

> 参照ページ: p.139

- **サーバーレスのベクトルストア**
  - 注意：**「serverless」は「ゼロまでスケールダウンする」という意味ではない**
    - 使っていないサーバーレス OpenSearch は**停止し忘れないこと**（さもないと課金が続く）
  - 試験では、**Bedrock Knowledge Bases を支える主要な実装として OpenSearch** が扱われる
    - ただし講師は、新しい **S3 vectors** 機能に取って代わられるかもしれないとコメントしている
- **Bedrock Knowledge Bases に限定されない**
  - **SageMaker AI、HuggingFace、カスタムモデル**とも統合して RAG を構成できる

| 検索方式 | 内容 |
|---|---|
| **SEMANTIC（セマンティック）検索** | **ベクトル検索**のこと。関連性はとらえにくく、**チャンク分割戦略**に左右される |
| **HYBRID（ハイブリッド）検索** | **ベクトル検索とキーワード検索を組み合わせる**。メタデータ用に**フィルタ可能なキーワードフィールドのインデックス化**が必要 |

- スライドでは「**This is important**」と強調されている

### OpenSearch のベクトルエンジン

> 参照ページ: p.140

```mermaid
flowchart TB
    V["ベクトル検索"] --> E["Exact Nearest Neighbor<br/>遅い"]
    V --> A["Approximate Nearest Neighbor ANN"]
    A --> H["Hierarchical Navigable Small World<br/>高速・高品質・シンプル / RAM 大"]
    A --> I["Inverted File IVF<br/>超大規模データ向け"]
```

※ スライドの文章から作成した図（スライドに図はありません）

- トップレベルのエンジン：**FAISS**（Facebook AI Similarity）、**NMSLib**（Non-Metric Space Library）、**Apache Lucene**
- **Exact Nearest Neighbor 検索**：**遅い**
- **Approximate Nearest Neighbor（ANN）検索**
  - **Hierarchical Navigable Small World**（スライドでは括弧内の略称が空欄 【要確認 p.140】）
    - **高速・高品質・シンプル**だが、**RAM を大量に使う**
  - **Inverted File（IVF）**
    - **非常に大きなデータセット**に向く。**再現率（recall）を速度・メモリと引き換え**にできる

#### チューニングパラメータ

> 参照ページ: p.140

| パラメータ | 意味 | 値を大きくすると |
|---|---|---|
| **M** | ノードあたりのエッジ数 | グラフが密になり**再現率が上がる**が、**メモリ使用量が増える** |
| **ef_construction** | KNN グラフ構築時に使う動的リストのサイズ | グラフの**精度が上がる**が、**インデックス作成速度が遅くなる** |
| **ef_search** | グラフをどれだけ徹底的に探索するか | **再現率が上がる**が、**検索性能が遅くなる** |

### ベクトルストアとしての OpenSearch：詳細（圧縮）

> 参照ページ: p.141

| 手法 | 内容 |
|---|---|
| **ベクトル圧縮（Vector compression）** | ANN の手法ごとに独自の圧縮手法がある（スライドでは「(, IVF)」と IVF 以外の手法名が欠落 【要確認 p.141】）。**密な埋め込み（dense embeddings）はすぐにかさむ** |
| **Binary vectors** | **ビット列**（バイトとして格納）。埋め込みではないが、**高速な距離検索**に使われる。**float32 と比べて 32 倍の圧縮** |
| **FP16** | **スカラー量子化（scalar quantization）**の一種。埋め込みの各次元を **32 ビットではなく 16 ビット**の値で格納する |

- FP16 の最後の項目は「What  does」で文が途切れている 【要確認 p.141】

### ベクトルストアとしての OpenSearch：詳細（シャーディングとマルチインデックス）

> 参照ページ: p.142

- **シャーディング戦略**
  - **シャードサイズと CPU の比率**のバランスを取る
  - **セマンティック検索には大きめのシャード（30〜50 GB）**
    - ベクトル検索は**シャード間の調整が少なくて済む**ため、**少数の大きなシャード**が有利
  - **ハイブリッド検索には小さめ（10〜30 GB）**
  - **OpenSearch Serverless ではこれが自動**
- **マルチインデックス方式**
  - 異なるドキュメントタイプは**それぞれ専用のインデックス**に入れる
    - コーパスごとに**性能をチューニング**できる
    - データの種類ごとに**異なる埋め込みモデル**を使いたい場合もある
  - 実現には何らかの**クエリルーティング**が必要

### OpenSearch の階層型インデックス（Hierarchical Indices）

> 参照ページ: p.143

```mermaid
flowchart TB
    T["Top-Level Index<br/>ID, title, summary, topic, detail index"]
    D1["Detail-Level Index<br/>ID, content, more data..."]
    D2["Detail-Level Index<br/>ID, content, more data..."]
    T ~~~ D1
    T ~~~ D2
```

- **トップレベルのインデックス**は**全体 / 要約レイヤー**として機能できる
  - このインデックスは**小さく高速**
  - ドメインごとの**より詳細なデータを持つインデックスへルーティング**する
  - 異なるドメインやデータタイプに**特化した複数インデックス**を実装する方法の一つ
    - それぞれ独自の**埋め込みモデル、シャードサイズ、チューニング**を持てる
- **FM（基盤モデル）を使って適切なインデックスへルーティング**することもできる

### ベクトルストアとしての OpenSearch：Neural Plugin

> 参照ページ: p.144

![OpenSearch Neural Plugin の構成図（スライド p.144）](images/08_p144_neural_plugin.png)

- 埋め込みモデルを **OpenSearch の ingest pipeline に統合**できる
- **「Neural queries」**：OpenSearch が**テキストクエリを受け取り、内部で埋め込みを生成**してベクトルクエリを行えるようにするだけのもの
- **OpenSearch Serverless と組み込みの Bedrock Knowledge Base 統合**を使う方法の**代替手段**
- Neural plugin により、OpenSearch は**検索時や取り込み時**に **Bedrock モデルを呼び出して埋め込みを取得**できる
