# Amazon Rekognition

> 参照ページ: p.597–600

## Amazon Rekognition とは

> 参照ページ: p.597

| 観点 | 内容 |
|---|---|
| **役割** | 機械学習で、**画像と動画**から**物体、人物、テキスト、シーン**を見つける |
| **顔分析（facial analysis）と顔検索（facial search）** | **ユーザーの本人確認**や**人数カウント**を行う |
| **顔のデータベース / 有名人との比較** | 「見覚えのある顔（familiar faces）」のデータベースを作成する、または有名人と比較する |
| **ユースケース** | **Labeling**、**Content Moderation**、**Text Detection**、**Face Detection and Analysis**（性別、年齢層、感情など）、**Face Search and Verification**、**Celebrity Recognition**、**Pathing**（例：スポーツの試合分析） |

## Custom Labels

> 参照ページ: p.598

| 観点 | 内容 |
|---|---|
| **例** | ソーシャルメディアの投稿から**自社のロゴ**を見つける、店舗の棚にある**自社製品**を識別する（NFL（National Football League）は、写真から自分たちのロゴを見つけるために使用） |
| **準備** | 学習用画像に**ラベルを付けて** Amazon Rekognition にアップロードする |
| **必要な画像数** | **数百枚以下**だけでよい |
| **モデル** | Amazon Rekognition が、その画像セットで**カスタムモデル**を作成する |
| **結果** | 以降の新しい画像は、**自分で定義したカスタムの方法**で分類される |

![Rekognition Custom Labels の流れ（スライド p.598）](images/04_p598_rekognition_custom_labels.png)

## Content Moderation

> 参照ページ: p.599

| 観点 | 内容 |
|---|---|
| **役割** | **不適切、望ましくない、または不快なコンテンツ**を自動的に検出する |
| **例** | ソーシャルメディア、放送メディア、広告などで**有害な画像**を除外する |
| **効果** | 人間によるレビューを、コンテンツ全体の **1〜5%** まで減らす |
| **人間によるレビュー** | **Amazon Augmented AI（Amazon A2I）** と統合されている |

### Custom Moderation Adaptors

> 参照ページ: p.599

![Rekognition Custom Moderation Adaptor の流れ（スライド p.599）](images/04_p599_custom_moderation_adaptor.png)

- 自分で用意した**ラベル付き画像セット**を使って、Rekognition の機能を拡張する
- Content Moderation の**精度を高める**、またはモデレーションの**特定のユースケース**を作成する

### Content Moderation API の流れ

> 参照ページ: p.600

![DetectModerationLabels API を使った画像の確認（スライド p.600）](images/04_p600_content_moderation_api.png)
