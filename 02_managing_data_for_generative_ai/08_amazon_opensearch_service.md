# Amazon OpenSearch Service

> 参照ページ: p.120–144

## Amazon OpenSearch Service 入門（Introducing Amazon OpenSearch Service）

> 参照ページ: p.120–129

- スライドの副題：**ペタバイト規模の分析とレポーティング**（Petabyte-scale analysis and reporting）（p.120）

### OpenSearch とは

> 参照ページ: p.121

| 観点 | 内容 |
|---|---|
| **由来** | **Elasticsearch と Kibana のフォーク** |
| **検索** | 検索エンジン（search engine） |
| **分析** | 分析ツール（analysis tool） |
| **可視化** | 可視化ツール（**Dashboards = Kibana**） |
| **データパイプライン** | データパイプライン（data pipeline）でもある。**Kinesis が Beats と LogStash の代わり**を担う |
| **スケール** | **水平スケール可能**（horizontally scalable） |

### Dashboards とは

> 参照ページ: p.122

![OpenSearch Dashboards の画面例（スライド p.122）](images/08_p122_dashboards_screen.png)

### OpenSearch の用途

> 参照ページ: p.123

| 用途 | 英語表記 |
|---|---|
| **全文検索** | Full-text search |
| **ログ分析** | Log analytics |
| **アプリケーション監視** | Application monitoring |
| **セキュリティ分析** | Security analytics |
| **クリックストリーム分析** | Clickstream analytics |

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

| 観点 | 内容 |
|---|---|
| **この例の構成** | **プライマリシャード 2 つ**と**レプリカ 2 つ**を持つインデックス |
| **アプリケーション側の実装** | **ノード間でリクエストをラウンドロビン**すべき |
| **書き込みリクエスト** | **プライマリシャード**にルーティングされ、その後レプリケートされる |
| **読み取りリクエスト** | **プライマリまたは任意のレプリカ**にルーティングされる |

### Amazon OpenSearch Service（マネージド）

> 参照ページ: p.127

| 項目 | 内容 |
|---|---|
| **管理形態** | **フルマネージド（ただしサーバーレスではない）**。現在は別途**サーバーレスのオプション**もある |
| **スケーリング** | **ダウンタイムなし**でスケールアップ／ダウン可能。ただし**自動ではない** |
| **料金** | 使った分だけ支払い（**インスタンス時間、ストレージ、データ転送**） |
| **ネットワーク** | ネットワーク分離（network isolation） |
| **AWS との統合** | **S3 バケット**（Lambda 経由で Kinesis へ）、**Kinesis Data Streams**、**DynamoDB Streams**、**CloudWatch / CloudTrail**、**Zone awareness** |

### Amazon OpenSearch のオプション

> 参照ページ: p.128

| オプション | 内容 |
|---|---|
| **専用マスターノード（Dedicated master node）** | 台数とインスタンスタイプを選択できる |
| **「ドメイン（Domains）」** | – |
| **スナップショット** | **S3** へ保存 |
| **Zone Awareness** | – |

### Cold / warm / UltraWarm / hot ストレージ

> 参照ページ: p.129

| 観点 | hot | UltraWarm（warm） | cold |
|---|---|---|---|
| **基盤** | インスタンスストアまたは **EBS** ボリューム（標準のデータノードが使用） | **S3 + キャッシュ** | **S3** |
| **性能** | **最速** | より低速（slower） | – |
| **コスト** | – | **大幅に低い** | **さらに安価** |
| **適した用途** | – | 書き込みの少ないインデックスに最適（**ログデータ / イミュータブルなデータ**など） | 「**古いデータに対する定期的な調査やフォレンジック分析**」 |
| **必須条件** | – | **専用マスターノードが必須** | **専用マスター**に加え、**UltraWarm の有効化**も必須 |
| **非互換** | – | – | データノードの **T2 / T3 インスタンスタイプ** |
| **fine-grained access control を使う場合** | – | – | OpenSearch Dashboards でユーザーを **cold_manager ロール**にマッピングする必要がある |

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

| 観点 | 内容 |
|---|---|
| **役割** | **インデックス管理ポリシーを自動化**する |
| **例：削除** | 一定期間後に**古いインデックスを削除** |
| **例：読み取り専用化** | 一定期間後にインデックスを**読み取り専用（read only）状態**に移行 |
| **例：ストレージの移動** | 時間の経過とともにインデックスを **hot -> UltraWarm -> cold ストレージ**へ移動 |
| **例：レプリカ削減** | 時間の経過とともに**レプリカ数を削減** |
| **例：スナップショット** | **インデックスのスナップショット**を自動化 |
| **ポリシーの実行間隔** | **30〜48 分ごと**。一斉に実行されないよう**ランダムなジッター（random jitter）**が入る |
| **通知** | 完了時に**通知を送る**こともできる |

### その他のインデックス管理

> 参照ページ: p.131

| 機能 | 目的・効果 | 内容 |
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

| 観点 | 内容 |
|---|---|
| **複製の対象** | インデックス / マッピング / メタデータを**ドメインをまたいで**レプリケートする |
| **仕組み** | **「follower」インデックスが「leader」インデックスからデータを pull** する |
| **目的：可用性** | 障害時の**高可用性**を確保する |
| **目的：レイテンシ** | データを**地理的に**レプリケートし、**レイテンシを改善**する |
| **必須条件** | **fine-grained access control** と **node-to-node encryption** |
| **「Remote Reindex」** | あるクラスターから別のクラスターへ、**オンデマンドで**インデックスをコピーできる |

### OpenSearch の安定性

> 参照ページ: p.133

| 観点 | 内容 |
|---|---|
| **専用マスターノード** | **3 台**がベスト。**「スプリットブレイン（split brain）」を回避**できる |
| **ディスク容量** | **使い切らない**こと。最小ストレージ要件は下の式 |
| **シャード数の決め方** | 下の式で計算する |
| **ノードあたりのシャード数** | まれに**制限が必要**な場合もある。ただし通常は先に**ディスク容量が不足**する |
| **インスタンスタイプの選び方** | **最低 3 ノード**。主に**ストレージ要件**で決まる。例：m6g.large.search、i3.4xlarge.search、i3.16xlarge.search |

- 最小ストレージ要件（おおよその値）：

```text
Source Data * (1 + Number of Replicas) * 1.45
```

- シャード数：

```text
(source data + room to grow) * (1 + indexing overhead) / desired shard size
```

### Amazon OpenSearch のセキュリティ

> 参照ページ: p.134

| セキュリティ手段 | 英語表記 |
|---|---|
| リソースベースのポリシー | Resource-based policies |
| アイデンティティベースのポリシー | Identity-based policies |
| IP ベースのポリシー | IP-based policies |
| **リクエスト署名** | Request signing |
| **VPC** | VPC |
| **Cognito** | Cognito |

### Dashboards の保護（Securing Dashboards）

> 参照ページ: p.135

![Dashboards の保護：リバースプロキシ経由のアクセス構成（スライド p.135）](images/08_p135_securing_dashboards.png)

| 観点 | 内容 |
|---|---|
| **Cognito** | Dashboards の保護に使える |
| **課題：外部から VPC 内に入るのは難しい** | 次のような方法がある：**EC2 上の Nginx リバースプロキシ**で ES ドメインへ転送、**ポート 5601 への SSH トンネル**、**VPC Direct Connect**、**VPN** |

### Amazon OpenSearch のアンチパターン

> 参照ページ: p.136

| アンチパターン | 理由 | より適したサービス |
|---|---|---|
| **OLTP** | トランザクションがない | **RDS または DynamoDB** |
| **アドホックなデータクエリ** | – | **Athena** |

- OpenSearch は**主に検索と分析のためのもの**であることを覚えておく

## Amazon OpenSearch Service のパフォーマンス（Amazon OpenSearch Service Performance）

> 参照ページ: p.137

### Amazon OpenSearch のパフォーマンス

> 参照ページ: p.137

```mermaid
flowchart TB
    A["ノード間のシャード割り当てが不均衡"] -->|"発生しうる"| M["JVM のメモリ圧迫<br/>（memory pressure）"]
    B["クラスター内のシャードが多すぎる"] -->|"発生しうる"| M
    M -->|"JVMMemoryPressure エラーが出る場合"| F1["シャード数を減らす"]
```

※ スライドの文章から作成した図（スライドに図はありません）

- **JVMMemoryPressure エラー**が出る場合、**シャード数を減らす**と性能が向上することがある
  - そのために、**古いインデックスや未使用のインデックスを削除**する

## Amazon OpenSearch Serverless（Amazon OpenSearch Serverless）

> 参照ページ: p.138

### Amazon OpenSearch Serverless

> 参照ページ: p.138

| 観点 | 内容 |
|---|---|
| **スケーリング** | **オンデマンドのオートスケーリング** |
| **操作の対象** | プロビジョニングされたドメインではなく**「collections」**。タイプは **「search」または「time series」** |
| **暗号化とポリシー** | **常に自分の KMS キーで暗号化**される。**保管時の暗号化（encryption at rest）は必須**。**Data access policies** がある。多数の collection にまたがって**セキュリティポリシー（security policies）**を設定することもできる |
| **容量の単位** | **OpenSearch Compute Units（OCU）** |
| **OCU の上限・下限** | **上限は設定可能**。**下限は常にインデックス用 2、検索用 2** |
| **Dashboards** | **サーバーレスの OpenSearch Dashboards** を含む |

## ベクトルストアとしての OpenSearch の利用とチューニング（Using and Tuning OpenSearch as a Vector Store）

> 参照ページ: p.139–144

### ベクトルストアとしての OpenSearch

> 参照ページ: p.139

| 観点 | 内容 |
|---|---|
| **形態** | **サーバーレスのベクトルストア** |
| **課金の注意** | **「serverless」は「ゼロまでスケールダウンする」という意味ではない**。使っていないサーバーレス OpenSearch は**忘れずに停止する**こと（さもないと課金が続く） |
| **試験での扱い** | **Bedrock Knowledge Bases を支える主要な実装は OpenSearch**。ただし講師は、新しい **S3 vectors** 機能に取って代わられるかもしれないとコメントしている |
| **Bedrock 以外との統合** | **Bedrock Knowledge Bases に限定されない**。RAG 用に **SageMaker AI、HuggingFace、カスタムモデル**とも統合できる |

| 観点 | SEMANTIC（セマンティック）検索 | HYBRID（ハイブリッド）検索 |
|---|---|---|
| **仕組み** | **ベクトル検索**のこと | **ベクトル検索とキーワード検索を組み合わせる** |
| **注意点** | 関連性はとらえにくいことがあり、**チャンク分割戦略**に左右されうる | メタデータ用に**フィルタ可能なキーワードフィールドのインデックス化**が必要 |

- SEMANTIC と HYBRID の違いは、スライドで「**This is important**」と強調されている

### OpenSearch のベクトルエンジン

> 参照ページ: p.140

```mermaid
flowchart TB
    V["ベクトル検索"] --> E["Exact Nearest Neighbor"]
    V --> A["Approximate Nearest Neighbor（ANN）"]
    A --> H["Hierarchical Navigable Small World"]
    A --> I["Inverted File（IVF）"]
```

※ スライドの文章から作成した図（スライドに図はありません）

| 検索手法 | 特徴 |
|---|---|
| **Exact Nearest Neighbor** | **遅い** |
| ANN：**Hierarchical Navigable Small World**（スライドでは括弧内の略称が空欄 【要確認 p.140】） | **高速・高品質・シンプル**だが、**RAM を大量に使う** |
| ANN：**Inverted File（IVF）** | **非常に大きなデータセット**により適する。**再現率（recall）を犠牲にして速度・メモリを改善**できる |

- トップレベルのエンジン：**FAISS**（Facebook AI Similarity）、**NMSLib**（Non-Metric Space Library）、**Apache Lucene**

#### チューニングパラメータ

> 参照ページ: p.140

| パラメータ | 意味 | 値を大きくすると |
|---|---|---|
| **M** | ノードあたりのエッジ数 | グラフが密になり**再現率が上がる**が、**メモリ使用量が増える** |
| **ef_construction** | KNN グラフに使う動的リストのサイズ | グラフの**精度が上がる**が、**インデックス作成速度が遅くなる** |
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

| 観点 | セマンティック検索 | ハイブリッド検索 |
|---|---|---|
| **シャードサイズ** | **大きめ（30〜50 GB）** | **小さめ（10〜30 GB）** |
| **理由** | ベクトル検索は**シャード間の調整が少なくて済む**ため、**より少数の、より大きなシャード**が有利 | – |

- シャーディングでは**シャードサイズと CPU の比率**のバランスを取る
- **OpenSearch Serverless では、これらのシャーディング戦略は自動**

| マルチインデックス方式 | 内容 |
|---|---|
| **基本方針** | 異なるドキュメントタイプは**それぞれ専用のインデックス**に入れる |
| **利点** | コーパスごとに**性能をチューニング**できる |
| **埋め込みモデル** | データの種類ごとに**異なる埋め込みモデル**を使いたい場合もある |
| **実現に必要なもの** | 何らかの**クエリルーティング** |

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

| トップレベルのインデックス | 内容 |
|---|---|
| **役割** | **全体 / 要約レイヤー**として機能できる |
| **特徴** | **小さく高速** |
| **ルーティング** | ドメインごとの**より詳細なデータを持つインデックスへルーティング**する |
| **位置づけ** | 異なるドメインやデータタイプに**特化した複数インデックス**を実装する方法の一つ。それぞれ独自の**埋め込みモデル、シャードサイズ、チューニング**を持つ |

- **FM（基盤モデル）を使って適切なインデックスへルーティング**することもできる

### ベクトルストアとしての OpenSearch：Neural Plugin

> 参照ページ: p.144

![OpenSearch Neural Plugin の構成図（スライド p.144）](images/08_p144_neural_plugin.png)

| 観点 | 内容 |
|---|---|
| **できること** | 埋め込みモデルを **OpenSearch の ingest pipeline に統合**できる |
| **Bedrock の呼び出し** | OpenSearch が**検索や取り込みの一環として Bedrock モデルを呼び出し、埋め込みを取得**できる |
| **「Neural queries」** | OpenSearch が**テキストクエリを受け取り、内部で埋め込みを生成**してベクトルクエリを行えるようにするだけのもの |
| **位置づけ** | **OpenSearch Serverless との組み込みの Bedrock Knowledge Base 統合**を使う方法の**代替手段** |
