# Amazon Quick

> 参照ページ: p.266–283

## Amazon Quick の紹介（Introducing Amazon Quick）

> 参照ページ: p.266–269

- **Amazon Quick**：**ビジネスユーザー向けの Agentic AI**（p.266）

### Amazon Quick とは

> 参照ページ: p.267

![Amazon Quick のチャット画面（スライド p.267）](images/07_p267_quick_chat_screen.png)

| 観点 | 内容 |
|---|---|
| **種類** | **仕事のための AI アシスタント**：チャット、リサーチ、**BI**、自動化、**ノーコードアプリ**を 1 か所に |
| **QuickSight との関係** | **QuickSight から進化**。Quick 内の「**Quick Sight**」として継続し、既存の API と統合はそのまま動く |
| **フルマネージド** | インフラ不要、ホストするモデル不要、ML の専門知識不要 |
| **グラウンディング** | **knowledge bases、connectors、構造化データ**を通じて自社システムに |
| **オープン標準** | **MCP** と **OpenAPI** で何でも接続できる |
| **利用形態** | Web、デスクトップアプリ、または **Chrome、Slack、Teams、Microsoft 365** に組み込み |

### Amazon Quick が解決する課題

> 参照ページ: p.268

![Amazon Quick の Space 画面（スライド p.268）](images/07_p268_quick_space_screen.png)

| 課題 | 内容 |
|---|---|
| **ナレッジの分散** | S3、SharePoint、Confluence、Drive、Slack、Jira、CRM に散らばっている |
| **汎用チャットボット** | エンタープライズデータが見えない。自信満々に答えるが**引用（citations）がない** |
| **BI がアナリスト頼み** | ビジネスユーザーは数字 1 つに何日も待つ |
| **手作業のリサーチ** | 何十ものタブをまたいで手作業で調査・統合 |
| **アクションのないインサイト** | 答えは得られても、Jira や Salesforce を開いて変更するのは人間 |
| **Shadow AI** | 社員が**未承認ツール**に機密データを貼り付ける |

### AWS 上の ChatGPT、Claude、Gemini ではなく Quick を選ぶ理由

> 参照ページ: p.269

![Amazon Quick のダッシュボード画面（スライド p.269）](images/07_p269_quick_dashboard_screen.png)

| 理由 | 内容 |
|---|---|
| **既存の ID 基盤** | IAM、**IAM Identity Center**、SAML 2.0、MFA、RBAC、SSO |
| **権限を考慮した回答** | エージェントは、ユーザーが**すでに閲覧できるものだけ**を返す |
| **プライベートなデータ経路** | **VPC**、**Direct Connect**、**Site-to-Site VPN** でオンプレミスのソースへ |
| **ネイティブな分析** | **Redshift、Athena、S3、SPICE** 上で分析（ファイルアップロードではない） |
| **データの管理** | データは自社の管理下にあり、**他社モデルの学習に使われない** |
| **AWS の契約** | 1 つの AWS 契約、請求、**リージョン選択**、コンプライアンス体制 |

## Amazon Quick の仕組み：Chat と Agents

> 参照ページ: p.270–272

### 構成要素（The Building Blocks）

> 参照ページ: p.270

```mermaid
flowchart LR
    C["Chat<br/>すべてのリクエストの入口"] --> A["Agents<br/>instructions, knowledge, tools"]
    A --> S["Spaces<br/>files, dashboards, datasets, actions"]
    S --> I["Integrations<br/>knowledge bases, connectors, extensions"]
    I --> F["Features<br/>Sight, Flows, Automate, Research, Apps"]
```

- すべてのリクエストは同じ **5 つのレイヤー**を通る

| レイヤー | 役割 |
|---|---|
| **Chat** | リクエストを**解釈**する |
| **Agents** | **計画**する |
| **Spaces** | **コンテキスト**を提供する |
| **Integrations** | 自社システムに**到達**する |
| **Features** | **実際の作業**を行う |

- 提供形態：Web アプリ、デスクトップアプリ、Chrome、Slack、Microsoft Teams、Microsoft 365

### Chat：メインのインターフェース

> 参照ページ: p.271

- **自然言語の 1 つの入口**：データからの回答、コンテンツ生成、**flow の実行**、**research の開始**、接続アプリでの**アクション実行**

#### 回答のスコープ（Scope the answer）

| スコープ | 対象 |
|---|---|
| **All data and apps** | spaces、dashboards、datasets、topics、knowledge bases、actions、モデルの知識 |
| **General knowledge** | **基盤モデルのみ**。エンタープライズリソースは使わない |
| **Specific data and apps** | 回答に使う**リソースを正確に選ぶ** |

#### 会話の中でできること（In the conversation）

| 機能 | 機能 |
|---|---|
| Agent picker | Chat with datasets |
| Web search | Upload files（**1 チャットあたり 20 ファイル**） |
| Invoke actions | Run flows |
| Source citations | Memory and personalisation |

### Chat Agents

> 参照ページ: p.272

```mermaid
flowchart TB
    IN["Instructions<br/>エージェントが何をし、どう振る舞うか"] --> CA["Chat agent"]
    KS["Knowledge sources<br/>spaces, dashboards, topics, knowledge bases"] --> CA
    T["Tools<br/>呼び出せる action connectors"] --> CA
```

- エージェント = **instructions + knowledge sources + tools**
- **Chat agent の回答は、呼び出したユーザーがすでに閲覧できる範囲に常に限定**される

| 境界の扱い | 内容 |
|---|---|
| **事前設定された（preconfigured）エージェント** | 割り当てられたリソースの中にとどまる |
| **unopinionated なエージェント** | 境界の判断を chat に任せる |

| 種類 | 内容 |
|---|---|
| **System chat agent**（「**My assistant**」） | 全員が利用可能。独自データを持たない**ベースのプランナー**で、チャット時にユーザーのリソースを解決する |
| **Custom chat agents** | ドメイン向けにペルソナとツールセットを持たせて作り、共有する。**作成できる人は管理者が制御** |

## Amazon Quick を自社データにグラウンディングする（Spaces、Knowledge、Index、Connectors）

> 参照ページ: p.273–275

### Spaces：チームの共有コンテキスト

> 参照ページ: p.273

```mermaid
flowchart LR
    subgraph IN["What goes into a space"]
        F["Uploaded files"]
        D["Dashboards"]
        T["Topics and datasets"]
        K["Knowledge bases"]
        A["Application actions"]
    end
    IN --> S["Space<br/>Owner / Viewer permissions<br/>scoped to a team or domain"]
    subgraph OUT["What draws on it"]
        C["Chat agents"]
        AP["Apps in Quick"]
        FR["Flows and Research"]
    end
    S --> OUT
```

- **space** = チームやドメインに限定された、データと Quick リソースの集まり
  - エージェントは**そのコンテキストからのみ**回答する

| ロール | できること |
|---|---|
| **Owner** | リソースの共有、リンク、リンク解除 |
| **Viewer** | 質問、ファイルのダウンロード |

- 注意: **space を共有しても、それだけでは基になるアセットへのアクセス権は付与されない**

### Knowledge と Quick Index

> 参照ページ: p.274

![Data sources → Quick Index → Knowledge bases（スライド p.274）](images/07_p274_quick_index.png)

| 観点 | 内容 |
|---|---|
| **Knowledge** | データソースのコンテンツを**インデックス化**したもの |
| **最適化の対象** | **AI 検索（retrieval）**、**セマンティック検索**、**引用付き回答** |
| **Quick Index** | **多数の knowledge bases が 1 つの Quick Index を共有**する |
| **アクセス制御** | **knowledge base 単位** |
| **持ち込み（Bring your own）** | **既存の Q Business index** や **Bedrock knowledge base** |
| **プールされたストレージ** | **Professional 25 GB**、**Enterprise 50 GB** |

### Connectors と Integrations

> 参照ページ: p.275

- 約 **50** のアプリケーションをサポート。統合タイプは **3 種類**
  - **ほとんどはアクションのみ**対応。knowledge base 対応のリストはずっと短い

| 統合タイプ | 内容 | 例 |
|---|---|---|
| **Action connectors** | 外部サービスへの**リアルタイム呼び出し**：データ読み取り、レコード更新、プロセス起動 | Slack、Teams、Jira、Salesforce、ServiceNow、GitHub、Notion、HubSpot、QuickBooks、Box、Asana |
| **Data access integrations** | 外部アプリに接続してそのデータに到達する。**knowledge bases の土台**で、分析には直接使わない | - |
| **Knowledge bases** | 選択したコンテンツを AI 検索と質問応答用に**インデックス化** | Amazon S3、SharePoint Online、OneDrive、Google Drive、Confluence Cloud、Web crawler |

| 拡張方法 | 内容 |
|---|---|
| **独自に構築** | **MCP サーバー**、**OpenAPI 仕様**、**REST API** |
| **Extensions** | Quick を Chrome、Slack、Teams、Microsoft 365 に組み込める |

## Quick Flows と Quick Automate による業務の自動化

> 参照ページ: p.276–278

### Quick Flows：定型タスクの自動化

> 参照ページ: p.276

![Quick Flows のエディタ画面（5 Whys Root Cause Analysis）（スライド p.276）](images/07_p276_quick_flow_editor.png)

| 観点 | 内容 |
|---|---|
| **flow とは** | 一度定義すれば必要なときにいつでも実行できる、**再利用可能なステップの並び** |
| **作り方（3 通り）** | **チャットの会話から生成** / **自然言語で記述** / **ビジュアルエディタ**で組み立て |
| **実行方法** | **ステップごとのガイド付き**、または**会話形式**（出力の調整やフォローアップ質問） |
| **共有** | **管理者が管理するライブラリ**に公開して組織全体で共有 |
| **対象** | あらゆるビジネスユーザー。**技術スキル不要** |

### Flow のステップタイプ（The Palette）

> 参照ページ: p.277

- ステップは **5 つのカテゴリ**から選ぶ

| カテゴリ | ステップ | 内容 |
|---|---|---|
| **User input** | Text、Files | 実行する人から flow に必要な情報を集める |
| **AI responses** | Chat agent、Research、Web search、General knowledge、UI agent、Create image | AI に何かを生成させる **6 つの方法** |
| **Data insights** | Spaces and knowledge bases、Dashboards and topics | 自社データから**グラウンディングされた回答**を得る |
| **Actions** | Application actions | Jira や Salesforce などの接続アプリで読み書きする |
| **Flow logic** | Reasoning groups | 1 つ以上のステップに実行指示を適用する |

- **Mix and match**：flow はタスクに応じて、必要な数だけ、必要な順序でこれらを使う

### Quick Flows と Quick Automate の比較

> 参照ページ: p.278

- **兄弟関係の 2 つの自動化機能**であり、1 つの製品のティアではない
  - **Automate は別のビルダー**で、「制限を引き上げた Flows」ではない

| 観点 | Quick Flows | Quick Automate |
|---|---|---|
| **使う人と目的** | あらゆるビジネスユーザーが定型タスクを自動化 | パワーユーザーが**エンドツーエンドのビジネスプロセス**を**エンタープライズ規模**でオーケストレーション |
| **対象** | 個人ユーザー：個人・チームの生産性 | 集中管理・全社規模。**特定ユーザーから独立して実行** |
| **範囲と期間** | 短いタスク：レポート生成、コンテンツ下書き、チケット対応 | **長時間・大量処理**：ローン申請、請求書処理、ベンダーコンプライアンス |
| **カスタマイズ** | シンプルなノーコードのビルディングブロック | 制御フローロジック、ケース管理、エラー処理、カスタムコード、**human-in-the-loop** |
| **利用可能なプラン** | **全プラン** | **Enterprise のみ**（Free、Plus では不可） |

## Amazon Quick で成果物を作る：Research と Apps

> 参照ページ: p.279–280

### Research Mode

> 参照ページ: p.279

```mermaid
flowchart LR
    subgraph SRC["Sources"]
        W["Web search"]
        U["Uploaded files"]
        SP["Spaces"]
        K["Knowledge bases"]
        A["Application actions"]
        TP["Third-party datasets<br/>Moody's, Dun & Bradstreet, HG Insights"]
    end
    SRC --> R["Quick Research<br/>define objective, select sources"]
    R --> O["Cited report<br/>Structured findings<br/>Citations and source tracing<br/>Minutes, not days"]
```

| 観点 | 内容 |
|---|---|
| **役割** | **複数ソースにまたがる深い調査**を行い、**構造化された引用付きレポート**を返す |
| **所要時間** | **数日ではなく数分** |
| **例** | 市場・競合分析、文献レビュー、規制調査、顧客インサイト |
| **Flows との関係** | **Flows の中のステップ**としても使える |

### Apps in Quick：ノーコード Web アプリケーション

> 参照ページ: p.280

```mermaid
flowchart TB
    D["Describe"] --> G["Generate"]
    G --> P["Preview"]
    P --> I["Iterate"]
    I --> PB["Publish"]
```

| 観点 | 内容 |
|---|---|
| **作り方** | アプリを**自然言語で説明**すると、エージェントが**その場でライブに作成**する（**5 つの会話ステップ**） |
| **例** | 受付フォーム、ステータストラッカー、計算ツール、ドキュメントビューア |
| **公開範囲** | **社内共有**、または**公開サイト** |

#### 得られるもの（What you get）

| 機能 | 機能 |
|---|---|
| Conversational authoring | Spaces integration |
| Live **Quick Sight** embeds | Persistent data storage |
| **Action connectors** | **SSO** and enterprise auth |
| Built-in AI inference | One-click publishing |


## Amazon Quick の運用：セキュリティ、料金、制限

> 参照ページ: p.281–283

### セキュリティとガバナンス

> 参照ページ: p.281

```mermaid
mindmap
  root(("Quick のセキュリティとガバナンス"))
    Identity
    Network
    Encryption
    Data controls
    Assurance
```

※ スライドの文章から作成した図（スライドに図はありません）

- Quick は、セキュリティチームが**すでに承認済み**の ID、ネットワーク、コンプライアンスの制御の上で動く

| 領域 | 内容 |
|---|---|
| **Identity** | IAM、**IAM Identity Center**、SAML 2.0 federation、Active Directory、MFA、RBAC、SSO |
| **Network** | **elastic network interfaces** 経由のプライベート **VPC** 接続、**Direct Connect**、**Site-to-Site VPN**、IP と VPC のアクセス制限 |
| **Encryption** | 転送中は **TLS 1.2 以上**。保存時は **SPICE のブロックレベル暗号化**。**KMS カスタマーマネージドキー**（**リソース作成前に**設定） |
| **Data controls** | **行レベルセキュリティ（Row-level security）**、マルチテナント用 **namespaces**、ドメインの allow-list、モバイルデバイス設定、データ主権の制御 |
| **Assurance** | **Guardrails** と有害性フィルター、**CloudTrail** 監査ログ、既存の AWS コンプライアンスプログラム。**データはモデルの学習に使われない** |

### 料金：4 つのプラン

> 参照ページ: p.282

- **30 日間のトライアル**あり。**Free と Plus は AWS アカウント不要**

| 項目 | Free | Plus | Professional | Enterprise |
|---|---|---|---|---|
| 料金 / ユーザー / 月 | $0 | $20（annual） | $20 | $40 |
| サインアップ | Email / ソーシャル | Email / ソーシャル | **AWS アカウント** | **AWS アカウント** |
| Custom chat agents | - | Yes | Yes | Yes |
| Shared spaces and knowledge bases | - | Yes | Yes | Yes |
| Create dashboards and datasets | - | - | - | **Yes** |
| **Quick Automate** | - | - | - | **Yes** |
| Pooled index storage | 約 1 GB | 10 GB | 25 GB | 50 GB |

| Free の補足 | 内容 |
|---|---|
| **利用者** | シングルユーザー |
| **agent-hour** | 公開された枠なし |
| **追加購入** | 不可 |
| **期限** | プラン自体は期限切れにならない（期限があるのは **30 日間の Plus トライアル**） |

| Professional と Enterprise の追加料金 | 金額 |
|---|---|
| **インフラ料金** | **$250 / アカウント / 月** |
| **agent hours の超過分**（月 **4 時間（Pro）/ 8 時間（Enterprise）**を超える分） | **$3 / agent hour**、**$6 / research hour** |
| **インデックスストレージの超過分** | **$5 / GB / 月** |

### 制限事項と注意点

> 参照ページ: p.283

- 本格導入の前に知っておくべきこと

| 項目 | 内容 |
|---|---|
| **リージョン** | **AWS GovCloud (US)** はクラシックな Quick Sight BI のみ。**AI 機能なし** |
| **Space の構造** | **Space はネストできない**。1 space あたり各タイプ**最大 20 リソース** |
| **Space の容量** | **10,000 ファイル、10 GB 未満**。PDF / Word / PowerPoint は 1 ファイル **500 MB**、その他は **50 MB** |
| **チャットのアップロード** | 通常のチャット会話は **20 ファイル**まで |
| **共有** | space を共有しても**リンクされたアセットへのアクセス権は付与されない**。削除されたアセットは**エラーを出さずに失敗**する |
| **アクセス制御** | デフォルトは **knowledge base 単位**。**ドキュメントレベルの ACL** は S3、SharePoint、Confluence、Google Drive で利用可能 |
| **Connectors** | ほとんどの統合は**アクションのみ**。knowledge base のソースリストはずっと短い |
| **プランによる制限** | **Quick Automate**、ダッシュボード作成、アセットの認定（asset certification）は **Enterprise のみ**。agent hours とインデックス超過は**別途課金** |
