# Amazon Comprehend（Comprehend・Lambda/Bedrock 連携・Comprehend Medical）

> 参照ページ: p.114–119

## Amazon Comprehend（Amazon Comprehend）

> 参照ページ: p.114–117

### Amazon Comprehend の概要

> 参照ページ: p.114

| 観点 | 内容 |
|---|---|
| **目的** | **自然言語処理（NLP: Natural Language Processing）** |
| **運用** | **フルマネージドかつサーバーレス** |
| **仕組み** | **機械学習**を使ってテキスト内のインサイトや関係性を見つける |

| テキストに対してできること | 内容 |
|---|---|
| **言語** | テキストの言語 |
| **抽出** | キーフレーズ、場所、人物、ブランド、イベント |
| **ポジティブ／ネガティブの度合い** | テキストがどの程度**ポジティブ／ネガティブ**かを理解 |
| **テキスト分析** | **トークン化と品詞（parts of speech）**を使用 |
| **自動整理** | テキストファイルの集合を**トピック別に自動整理** |

| ユースケース例 | 内容 |
|---|---|
| **顧客とのやり取り（メール）の分析** | 良い体験・悪い体験につながる要因を見つける |
| **記事の作成・グループ化** | Comprehend が見つけたトピックごとに行う |

### Comprehend – Custom Classification

> 参照ページ: p.115

![Comprehend Custom Classification の学習と分類の流れ（スライド p.115）](images/07_p115_comprehend_custom_classification.png)

| 観点 | 内容 |
|---|---|
| **役割** | **自分で定義したカテゴリ（クラス）**にドキュメントを分類する |
| **例** | 顧客メールを分類し、顧客リクエストの種類に応じたガイダンスを提供できるようにする |
| **対応形式** | テキスト、PDF、Word、画像… |

| 分析方式 | ドキュメント数 | 処理 |
|---|---|---|
| **Real-time Analysis** | 単一 | **同期** |
| **Async Analysis** | 複数（**バッチ**） | **非同期** |

### 固有表現認識（NER: Named Entity Recognition）

> 参照ページ: p.116

- **NER**：**テキストから**、人物・場所・組織・日付、その他の標準カテゴリなど、**あらかじめ定義された汎用的なエンティティ**を抽出する

![Comprehend の NER 画面例：入力テキストと抽出されたエンティティ一覧（スライド p.116）](images/07_p116_ner_console.png)

- 画面例の抽出結果（例：「123 Main St」は Entity: LOCATION、Confidence: 0.98）：

| Entity | Type |
|---|---|
| Zhang Wei | Person |
| John | Person |
| AnyCompany Financial Services, LLC | Organization |
| 1111-0000-1111-0008 | Other |
| $24.53 | Quantity |
| July 31st | Date |
| XXXXXX1111 | Other |
| XXXXX0000 | Other |
| Sunshine Spa | Organization |
| 123 Main St | Location |

### Comprehend – Custom Entity Recognition

> 参照ページ: p.117

![Comprehend Custom Entity Recognition の学習と抽出の流れ（スライド p.117）](images/07_p117_comprehend_custom_entity_recognition.png)

| 観点 | 内容 |
|---|---|
| **役割** | **特定の用語や名詞句**についてテキストを分析する |
| **抽出対象** | 保険証券番号（policy numbers）のような用語、**顧客のエスカレーション**を示唆するフレーズなど、**自社のビジネスに固有のもの**なら何でも |
| **学習データ** | **カスタムデータ**（エンティティのリストと、それを含むドキュメントなど）でモデルを学習させる |
| **分析方式** | **Real-time** または **Async** |

## Comprehend・Lambda・Bedrock の組み合わせ（Using Comprehend, Lambda, and Bedrock together）

> 参照ページ: p.118

### Comprehend と Lambda によるデータ品質向上

> 参照ページ: p.118

![Comprehend と Lambda によるデータ品質向上の構成図（スライド p.118）](images/07_p118_comprehend_lambda_bedrock.png)

- データが **Bedrock に届く前**に、**Lambda 関数から Amazon Comprehend を呼び出して**前処理できる

| Comprehend でできること | 内容 |
|---|---|
| **Redact PII** | PII の秘匿化 |
| **Extract entities** | エンティティの抽出 |
| **Detect language** | 言語の検出 |
| **Classify the data** | データの分類 |

| 応用例 | タイミング |
|---|---|
| 文字起こし（transcripts）の**クリーンアップ** | **Knowledge Base に入れる前** |
| ユーザー生成コンテンツの**事前スクリーニング** | **エージェントに渡す前** |

## Amazon Comprehend Medical（Amazon Comprehend Medical）

> 参照ページ: p.119

### Amazon Comprehend Medical の概要

> 参照ページ: p.119

```mermaid
flowchart LR
    IN["ドキュメント<br/>個別 または S3 でバッチ"] --> CM["Amazon Comprehend Medical"]
    CM --> E["エンティティとして抽出<br/>処方・処置・診断・PHI"]
    CM -->|"PHI 用の別 API"| P["DetectPHI<br/>DetectEntities ではなく"]

    classDef ml fill:#01A88D,stroke:#016b5a,color:#fff
    class CM ml
```

※ スライドの文章から作成した図（スライドに図はありません）

| 観点 | 内容 |
|---|---|
| **位置づけ** | 医療用途向けの、**HIPAA 認定（HIPAA-certified）**版の Comprehend |
| **抽出** | 健康データを**エンティティとして抽出**するよう**事前学習済み**：処方（prescriptions）、処置（procedures）、診断（diagnoses）、**保護対象保健情報（PHI: protected health information）** |
| **PHI 用の API** | **別の API** を使う：**DetectEntities ではなく DetectPHI** |
| **検索** | 特定の**医療オントロジー**を検索できる |
| **処理単位** | **個別ドキュメント**、または **S3 上でのバッチ** |
| **セキュリティ** | **VPC Endpoints / PrivateLink** と統合できる |
| **応用の可能性** | **後処理（post-processing）**のシナリオで **PHI の検出**に使える可能性がある |
