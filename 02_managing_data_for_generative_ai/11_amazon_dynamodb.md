# Amazon DynamoDB（Amazon DynamoDB）

> 参照ページ: p.160–188

## Amazon DynamoDB の基礎（Amazon DynamoDB）

> 参照ページ: p.160–166

### 従来型アーキテクチャ（Traditional Architecture）

> 参照ページ: p.160

![従来型アーキテクチャ：Clients、Application Layer（Elastic Load Balancer・Auto Scaling group の EC2）、Database Layer（Amazon RDS）（スライド p.160）](images/11_p160_traditional_architecture.png)

| 観点 | 従来のアプリケーション |
|---|---|
| **データベース** | **RDBMS** を利用する |
| **クエリ言語** | **SQL** |
| **データのモデル化** | モデル化の方法に**強い制約（要件）**がある |
| **可能な処理** | **JOIN・集計（aggregation）・複雑な計算** |
| **垂直スケーリング（Vertical scaling）** | より強力な CPU / RAM / IO にする |
| **水平スケーリング（Horizontal scaling）** | EC2 / RDS **Read Replicas** を追加して**読み取り能力**を上げる |

### NoSQL データベース

> 参照ページ: p.161

| 観点 | 従来型（RDBMS、p.160） | NoSQL |
|---|---|---|
| **種類** | リレーショナル | **非リレーショナル**で、**分散型** |
| **例** | MySQL、PostgreSQL など | MongoDB、DynamoDB など |
| **JOIN** | 可能 | **サポートしない**（またはサポートが限定的） |
| **クエリに必要なデータ** | – | **すべて 1 行の中に存在**する |
| **集計（SUM、AVG など）** | 可能 | **行わない** |
| **スケーリング** | 垂直・水平（Read Replicas） | **水平** |

- NoSQL と SQL に「正解・不正解」はない。データのモデル化の仕方と、ユーザーのクエリの考え方が異なるだけ

### Amazon DynamoDB の特徴

> 参照ページ: p.162

| 観点 | 内容 |
|---|---|
| **種類** | **NoSQL データベース**（リレーショナルデータベースではない） |
| **運用・可用性** | **フルマネージド**。**複数 AZ 間でのレプリケーション**による高可用性 |
| **スケール** | 大規模ワークロードまでスケールする**分散データベース**：**毎秒数百万リクエスト**、**数兆行**、**数百 TB** のストレージ |
| **性能** | 高速で一貫している（取得時の**低レイテンシー**） |
| **IAM との統合** | セキュリティ・認可・管理のため |
| **DynamoDB Streams** | **イベント駆動型プログラミング**が可能になる |
| **コスト** | 低コストで、**auto-scaling** 機能を持つ |
| **テーブルクラス** | **Standard** と **Infrequent Access（IA）** |

### DynamoDB の基本

> 参照ページ: p.163

| 構成要素 | 内容 |
|---|---|
| **テーブル（Tables）** | DynamoDB はテーブルで構成される |
| **Primary Key** | 各テーブルが持つ。**テーブルの作成時に決める必要がある** |
| **アイテム（items = 行）** | 各テーブルが**無制限の数**を持てる。1 アイテムの**最大サイズは 400KB** |
| **属性（attributes）** | 各アイテムが持つ。後から追加可能、null も可 |

| サポートされるデータ型の分類 | データ型 |
|---|---|
| **Scalar Types** | String, Number, Binary, Boolean, Null |
| **Document Types** | List, Map |
| **Set Types** | String Set, Number Set, Binary Set |

### Primary Key

> 参照ページ: p.164–165

#### Option 1：Partition Key（HASH）

> 参照ページ: p.164

- Partition key は**アイテムごとに一意**でなければならない
- データが分散されるよう、Partition key は**「多様（diverse）」**でなければならない
- 例：users テーブルの "User_ID"

| User_ID（Partition Key = **Primary Key**） | First_Name（Attribute） | Last_Name（Attribute） | Age（Attribute） |
|---|---|---|---|
| 7791a3d6-... | John | William | 46 |
| 873e0634-... | Oliver | （空） | 24 |
| a80f73a1-... | Katie | Lucas | 31 |

#### Option 2：Partition Key + Sort Key（HASH + RANGE）

> 参照ページ: p.165

- **組み合わせ**がアイテムごとに一意でなければならない
- データは **partition key ごとにグループ化**される
- 例：users-games テーブル。Partition Key に "User_ID"、Sort Key に "Game_ID"（2 つ合わせて **Primary Key**）

| User_ID（Partition Key） | Game_ID（Sort Key） | Score（Attribute） | Result（Attribute） | 補足 |
|---|---|---|---|---|
| 7791a3d6-... | 4421 | 92 | Win | – |
| 873e0634-... | 1894 | 14 | Lose | 次の行と**同じ partition key・異なる sort key** |
| 873e0634-... | 4521 | 77 | Win | 前の行と**同じ partition key・異なる sort key** |

### Partition Key の演習

> 参照ページ: p.166

- 題材：映画データベースを作る
- 問い：**データの分散を最大化**する最適な Partition Key はどれか？

| 候補 | 評価 |
|---|---|
| **movie_id** | **カーディナリティが最も高い**ので良い候補 |
| producer_name | （スライドに評価の記載なし） |
| leader_actor_name | （スライドに評価の記載なし） |
| movie_language | 取りうる値が少なく、英語に偏る可能性があるので Partition Key として良い選択ではない |

## Amazon DynamoDB の WCU と RCU（Amazon DynamoDB - WCU & RCU）

> 参照ページ: p.167–174

### 読み取り / 書き込みキャパシティモード

> 参照ページ: p.167

- テーブルのキャパシティ（読み取り / 書き込みスループット）の管理方法を制御する

| 項目 | **Provisioned Mode** | **On-Demand Mode（デフォルト）** |
|---|---|---|
| 設定 | 毎秒の読み取り / 書き込み数を**自分で指定** | ワークロードに応じて読み書きが**自動でスケールアップ / ダウン** |
| キャパシティ計画 | **事前に計画が必要** | **不要** |
| 料金 | プロビジョニングした読み取り・書き込みキャパシティユニットに対して支払う | **使った分だけ**支払う。より高価（$$$） |

- モードの切り替えは **24 時間に 1 回**可能

### Provisioned モード

> 参照ページ: p.168

| 観点 | 内容 |
|---|---|
| **必須の設定** | テーブルには、プロビジョニングされた読み取り・書き込みキャパシティユニットが必要 |
| **Read Capacity Units（RCU）** | 読み取りのスループット |
| **Write Capacity Units（WCU）** | 書き込みのスループット |
| **auto-scaling** | 需要に合わせてスループットを自動調整するよう設定できる（オプション） |
| **"Burst Capacity"** | **一時的に**スループットを超過できる |
| **Burst Capacity を使い切った場合** | **"ProvisionedThroughputExceededException"** が発生する。その場合は **exponential backoff（エクスポネンシャルバックオフ）でのリトライ**が推奨される |

```mermaid
flowchart TB
    A["プロビジョニングした<br/>スループットを超過"] --> B["Burst Capacity で<br/>一時的に対応"]
    B --> C["Burst Capacity を消費し切る"]
    C --> D["ProvisionedThroughputExceededException"]
    D --> E["exponential backoff で<br/>リトライ"]
```

※ スライドの文章から作成した図（スライドに図はありません）

### Write Capacity Units（WCU）

> 参照ページ: p.169

- **1 WCU = サイズ 1 KB までのアイテムを毎秒 1 回書き込み**
- アイテムが 1 KB より大きい場合は、より多くの WCU を消費する

| 例 | 条件 | 計算 |
|---|---|---|
| 例 1 | 毎秒 10 アイテム、サイズ 2 KB | 10 * (2 KB / 1 KB) = **20 WCUs** |
| 例 2 | 毎秒 6 アイテム、サイズ 4.5 KB | 6 * (5 KB / 1 KB) = **30 WCUs**（4.5 KB は上の KB に**切り上げ**） |
| 例 3 | **毎分** 120 アイテム、サイズ 2 KB | (120 / 60) * (2 KB / 1 KB) = **4 WCUs** |

### Strongly Consistent Read と Eventually Consistent Read

> 参照ページ: p.170

![Strongly Consistent Read と Eventually Consistent Read：Amazon DynamoDB 内の Server 1〜3 とレプリケーション（スライド p.170）](images/11_p170_consistent_read_replication.png)

| 項目 | **Eventually Consistent Read（デフォルト）** | **Strongly Consistent Read** |
|---|---|---|
| 書き込み直後の読み取り | レプリケーションのため、**古いデータ（stale data）**を取得する可能性がある | **正しいデータ**を取得できる |
| 設定方法 | － | API 呼び出し（GetItem、BatchGetItem、Query、Scan）で **"ConsistentRead" パラメータを True** に設定 |
| RCU 消費 | － | **RCU を 2 倍消費** |

### Read Capacity Units（RCU）

> 参照ページ: p.171

- **1 RCU = サイズ 4 KB までのアイテムに対して、毎秒 1 回の Strongly Consistent Read、または毎秒 2 回の Eventually Consistent Read**
- アイテムが 4 KB より大きい場合は、より多くの RCU を消費する

| 例 | 条件 | 計算 |
|---|---|---|
| 例 1 | 毎秒 10 回の Strongly Consistent Read、サイズ 4 KB | 10 * (4 KB / 4 KB) = **10 RCUs** |
| 例 2 | 毎秒 16 回の Eventually Consistent Read、サイズ 12 KB | (16 / 2) * (12 KB / 4 KB) = **24 RCUs** |
| 例 3 | 毎秒 10 回の Strongly Consistent Read、サイズ 6 KB | 10 * (8 KB / 4 KB) = **20 RCUs**（6 KB は 8 KB に**切り上げ**が必要） |

### パーティションの内部構造

> 参照ページ: p.172

![DynamoDB パーティションの内部構造：Hash function が書き込み先の Partition を決める（スライド p.172）](images/11_p172_dynamodb_partitions_internal.png)

- データは**パーティション（partitions）**に保存される
- Partition Key は**ハッシュアルゴリズム**を通り、どのパーティションに入るかが決まる
- **WCU と RCU はパーティション間に均等に分散**される

| 計算する値 | 計算式 |
|---|---|
| キャパシティによるパーティション数 | (RCUs Total / 3000) + (WCUs Total / 1000) |
| サイズによるパーティション数 | Total Size / 10 GB |
| **パーティション数** | ceil(max(キャパシティによるパーティション数, サイズによるパーティション数)) |

### スロットリング（Throttling）

> 参照ページ: p.173

- プロビジョニングした RCU または WCU を超えると **"ProvisionedThroughputExceededException"** が発生

| 原因 | 内容 |
|---|---|
| **Hot Keys** | 1 つの partition key が読まれすぎる（例：人気アイテム） |
| **Hot Partitions** | – |
| **非常に大きなアイテム** | RCU と WCU は**アイテムサイズに依存**することに注意 |

| 解決策 | 内容 |
|---|---|
| **exponential backoff** | 例外発生時に行う（**SDK に組み込み済み**） |
| **partition key の分散** | できるだけ分散させる |
| **DynamoDB Accelerator（DAX）** | **RCU の問題なら**使える |

### On-Demand モード

> 参照ページ: p.174

| 観点 | 内容 |
|---|---|
| **スケーリング** | ワークロードに応じて読み書きが**自動でスケールアップ / ダウン** |
| **キャパシティ計画（WCU / RCU）** | **不要** |
| **WCU & RCU の上限** | **無制限、スロットリングなし** |
| **課金** | **使用した**読み書きに対して **RRU** と **WRU** の単位で課金される |
| **Read Request Units（RRU）** | 読み取りのスループット（RCU と同じ） |
| **Write Request Units（WRU）** | 書き込みのスループット（WCU と同じ） |
| **価格** | Provisioned キャパシティより **2.5 倍高価**（注意して使う） |
| **ユースケース** | **未知のワークロード**、**予測できないアプリケーショントラフィック**など |

## Amazon DynamoDB の基本 API（Amazon DynamoDB - Basic APIs）

> 参照ページ: p.175–181

```mermaid
flowchart TB
    API["DynamoDB の基本 API"] --> W["書き込み<br/>PutItem / UpdateItem / Conditional Writes"]
    API --> R["読み取り<br/>GetItem / Query / Scan"]
    API --> D["削除<br/>DeleteItem / DeleteTable"]
    API --> B["バッチ<br/>BatchWriteItem / BatchGetItem"]
    API --> P["PartiQL"]
```

※ スライドの文章から作成した図（スライドに図はありません）

### データの書き込み

> 参照ページ: p.175

| API / 機能 | 動作 | 特徴 |
|---|---|---|
| **PutItem** | 新しいアイテムを作成、または古いアイテム（同じ Primary Key）を**完全に置き換える** | WCU を消費 |
| **UpdateItem** | 既存アイテムの**属性を編集**する。存在しなければ新しいアイテムを追加する | **Atomic Counters**（**無条件に**インクリメントされる数値属性）の実装に使える |
| **Conditional Writes** | 条件を満たす場合**のみ**書き込み / 更新 / 削除を受け付け、満たさない場合はエラーを返す | アイテムへの**同時アクセス**に役立つ。**性能への影響なし** |

### データの読み取り：GetItem

> 参照ページ: p.176

| 観点 | 内容 |
|---|---|
| **読み取りの基準** | **Primary key**（**HASH** または **HASH+RANGE**） |
| **デフォルトの整合性** | **Eventually Consistent Read** |
| **オプション** | **Strongly Consistent Reads**（RCU が**より多く**必要、時間が長くかかる可能性あり） |
| **ProjectionExpression** | 指定すると、特定の属性**のみ**を取得できる |

### データの読み取り：Query

> 参照ページ: p.177

| 指定 | 対象 | 内容 |
|---|---|---|
| **KeyConditionExpression** | Partition Key の値 | **必須**。**= 演算子のみ** |
| **KeyConditionExpression** | Sort Key の値 | **任意**。=, <, <=, >, >=, Between, Begins with |
| **FilterExpression** | **キー以外の属性のみ**（HASH / RANGE 属性は不可） | Query 操作の**後**（データが返される**前**）の追加フィルタリング |

| 観点 | 内容 |
|---|---|
| **返されるもの** | **Limit** で指定した数のアイテム、または**最大 1 MB** のデータ |
| **ページネーション** | 結果に対して可能 |
| **Query できる対象** | **テーブル**、**Local Secondary Index**、**Global Secondary Index** |

### データの読み取り：Scan

> 参照ページ: p.178

| 観点 | Scan | Parallel Scan |
|---|---|---|
| **動作** | **テーブル全体をスキャン**してからデータを絞り込む（**非効率**） | **複数のワーカー**が複数のデータセグメントを**同時に**スキャンする |
| **用途** | – | **より高速**にしたい場合 |
| **RCU** | **大量に消費**する | **スループットと消費 RCU が増える** |
| **影響を抑える方法** | **Limit** を使うか、結果のサイズを減らして一時停止する | 通常の Scan と同様に抑える |

- 最大 **1 MB** のデータを返す。読み続けるには**ページネーション**を使う
- **ProjectionExpression** と **FilterExpression** を使える（**RCU は変わらない**）

### データの削除

> 参照ページ: p.179

| API | 内容 |
|---|---|
| **DeleteItem** | 個別のアイテムを削除する。**条件付き削除**も可能 |
| **DeleteTable** | テーブル全体とそのすべてのアイテムを削除する。全アイテムに DeleteItem を呼ぶより**はるかに速い** |

### バッチ操作

> 参照ページ: p.180

- **API 呼び出し回数を減らす**ことでレイテンシーを削減できる
- 操作は効率化のため**並列**に実行される
- バッチの一部が失敗することがある。その場合は**失敗したアイテムを再試行**する必要がある

| 項目 | **BatchWriteItem** | **BatchGetItem** |
|---|---|---|
| 1 回の呼び出しの上限 | PutItem / DeleteItem を**最大 25 件** | **最大 100 アイテム** |
| データ量の上限 | 書き込み**最大 16 MB**、1 アイテム**最大 400 KB** | **最大 16 MB** |
| 備考 | **アイテムの更新は不可**（UpdateItem を使う） | 1 つ以上のテーブルからアイテムを返す。レイテンシー最小化のため並列に取得 |
| 失敗した操作 | **UnprocessedItems**（exponential backoff または WCU 追加） | **UnprocessedKeys**（exponential backoff または RCU 追加） |

### PartiQL

> 参照ページ: p.181

| 観点 | 内容 |
|---|---|
| **役割** | DynamoDB 向けの **SQL 互換クエリ言語** |
| **できること** | SQL を使って DynamoDB のデータを select / insert / update / delete できる |
| **クエリの範囲** | **複数の DynamoDB テーブルにまたがる**クエリを実行できる |
| **クエリの実行元** | AWS Management Console、NoSQL Workbench for DynamoDB、DynamoDB APIs、AWS CLI、AWS SDK |

```sql
SELECT OrderID, Total
FROM Orders
WHERE OrderID IN [1, 2, 3]
ORDER BY OrderID DESC
```

## Amazon DynamoDB DAX（Amazon DynamoDB DAX）

> 参照ページ: p.182–183

### DynamoDB Accelerator（DAX）

> 参照ページ: p.182

![DAX：Application ↔ DAX Cluster（キャッシュノード）↔ Amazon DynamoDB（テーブル）（スライド p.182）](images/11_p182_dax_cluster.png)

| 観点 | 内容 |
|---|---|
| **役割** | DynamoDB 向けの**フルマネージド・高可用・シームレスなインメモリキャッシュ** |
| **性能** | キャッシュされた読み取りとクエリで**マイクロ秒レベルのレイテンシー** |
| **アプリケーションへの影響** | **ロジックの変更が不要**（既存の DynamoDB API と互換） |
| **解決する課題** | **"Hot Key" 問題**（読み取りが多すぎる） |
| **キャッシュの TTL** | **5 分**（デフォルト） |
| **クラスターのノード数** | **最大 10 ノード** |
| **Multi-AZ** | 対応。本番環境では**最低 3 ノード**を推奨 |
| **セキュリティ** | KMS による保存時の暗号化、VPC、IAM、CloudTrail など |

### DAX と ElastiCache の比較

> 参照ページ: p.183

![DAX と ElastiCache の使い分け：Application から Amazon ElastiCache と DAX → Amazon DynamoDB（スライド p.183）](images/11_p183_dax_vs_elasticache.png)

| 用途 | 使うサービス |
|---|---|
| **個々のオブジェクトのキャッシュ**、**Query & Scan のキャッシュ** | **DynamoDB Accelerator（DAX）** → Amazon DynamoDB |
| **集計結果の保存（Store Aggregation Result）** | **Amazon ElastiCache** |

## Amazon DynamoDB の TTL（Amazon DynamoDB - TTL）

> 参照ページ: p.184

### DynamoDB の Time To Live（TTL）

> 参照ページ: p.184

![DynamoDB TTL：Expiration Process と Deletion Process、SessionData テーブル（スライド p.184）](images/11_p184_dynamodb_ttl.png)

| 観点 | 内容 |
|---|---|
| **役割** | **有効期限のタイムスタンプを過ぎたアイテムを自動削除**する |
| **コスト** | **WCU を消費しない**（追加コストなし） |
| **TTL 属性の要件** | **"Number" データ型**で、値は **"Unix Epoch timestamp"** でなければならない |
| **削除のタイミング** | 期限切れから**数日以内** |
| **まだ削除されていない期限切れアイテム** | **reads / queries / scans に現れる**（不要ならフィルタで除外する） |
| **インデックス** | 期限切れアイテムは **LSI と GSI の両方**からも削除される |
| **DynamoDB Streams** | 期限切れアイテムごとの**削除操作が入る**（期限切れアイテムの復旧に役立つことがある） |
| **ユースケース** | 現在のアイテムのみを保持して保存データを削減する、規制上の義務を順守する など |

## DynamoDB と生成 AI（DynamoDB and Generative AI）

> 参照ページ: p.185–188

### 生成 AI における DynamoDB

> 参照ページ: p.185

| 生成 AI での役割 | 内容 |
|---|---|
| **ベクトルストア** | ベクトルストアと**しても**使えるようになった。**Vector indexes** により、テーブル内に保存した埋め込み（embeddings）に対する**類似検索**が可能（詳細は次節） |
| **モデルへのデータ提供** | **ほぼリアルタイムのデータ**を提供できる |
| **チャット履歴の保存・取得** | **高速**な手段としても使える。AI エージェントの **"Long term memory"（長期記憶）**になり、チャットボットの**コンテキスト認識（context awareness）**に重要 |

#### チャットボットアーキテクチャの例

> 参照ページ: p.185

![チャットボットアーキテクチャ：User、Streamlit UI、API Layer、Langchain、DynamoDB、Bedrock LLM（スライド p.185）](images/11_p185_chatbot_architecture.png)

- 出典（スライド記載）：https://aws.amazon.com/blogs/database/build-a-scalable-context-aware-chatbot-with-amazon-dynamodb-amazon-bedrock-and-langchain/

### DynamoDB Vector Indexes

> 参照ページ: p.186

![DynamoDB Vector Indexes：App / AI agent → SearchVectors API → Amazon DynamoDB table → RAG（スライド p.186）](images/11_p186_dynamodb_vector_indexes.png)

| 観点 | 内容 |
|---|---|
| **役割** | 運用データと**一緒に保存された埋め込み**に対する**類似検索** |
| **検索 API** | 新しい **SearchVectors API**：**近似最近傍探索（approximate nearest neighbor, ANN）** |
| **不要になるもの** | **別のベクトル DB**、**同期パイプライン** |
| **距離関数** | **COSINE**、**EUCLIDEAN**、**DOT_PRODUCT**。テキスト埋め込みには **COSINE が安全なデフォルト** |
| **検索範囲の絞り込みとスケール** | **partition key** と**インラインフィルタ**を使う（どちらも任意） |
| **Projections** | **global secondary indexes** と同様に動作する：射影された属性**のみ**が返る |
| **併用できる機能** | **Streams**、**TTL**、**global tables**、**point-in-time recovery** |
| **インデックス数の上限** | **テーブルあたり最大 5 個** |
| **ユースケース** | **RAG**、**セマンティック検索**、**エージェントメモリ**、**レコメンデーション** |

### Vector Indexes の制限と DynamoDB を選ぶ理由

> 参照ページ: p.187

#### 制限（Limitations）

> 参照ページ: p.187

| 項目 | 制限 |
|---|---|
| **キャパシティモード** | **On-demand のみ** |
| **検索結果** | **近似（ANN）** |
| **ベクトルの保存形式** | **32 ビット浮動小数点** |
| **読み取り方法** | **SearchVectors 経由のみ**。Query、Scan、PartiQL、DAX、きめ細かいアクセス制御（fine-grained access control）は**使えない** |
| **レスポンス** | 上限 **16 MB**、**ページネーションなし** |
| **インラインフィルタ** | **等価条件のみ** |
| **距離関数と projection** | **インデックス作成時に固定**される |
| **料金** | インデックスの書き込みと検索は**バイト単位で課金（最小 1 KB）**。通常のテーブル料金に**上乗せ**される |

#### 他のベクトルストアと比べて選ぶ理由

> 参照ページ: p.187

| 選択肢 | 長所 | 短所 |
|---|---|---|
| **DynamoDB Vector Indexes** | 運用データ（およびチャット履歴）が**すでに DynamoDB にある**ため、別のベクトル DB への**レプリケーションパイプラインが不要**。**サーバーレス、低レイテンシー**で、エージェントメモリとセマンティックな想起を **1 つのテーブル**で実現 | 上記の制限あり |
| **S3 Vectors** | 大規模で**めったにクエリされない**ベクトル集合には**より安い** | **レイテンシーがより高い** |
| **OpenSearch** | **よりリッチな検索**（**ハイブリッド、全文検索、exact k-NN**） | 管理するものと支払いが**より多い** |

### DynamoDB と OpenSearch

> 参照ページ: p.188

![Amazon DynamoDB → Amazon OpenSearch Service ↔ Amazon Bedrock（スライド p.188）](images/11_p188_dynamodb_opensearch_bedrock.png)

| 観点 | 内容 |
|---|---|
| **統合方式** | OpenSearch との **Zero-ETL 統合** |
| **使い方** | DynamoDB から OpenSearch への**パイプライン**を作成でき、そのうえで OpenSearch を Bedrock の**ベクトルストア**として使う |
| **用途** | DynamoDB のデータを **Knowledge Bases** に取り込む方法の**一つ** |
