# Amazon Transcribe（AWS Transcribe）

> 参照ページ: p.111–113

## Amazon Transcribe の概要

> 参照ページ: p.111

```mermaid
flowchart LR
    A["音声<br/>（スライドではイラスト）"] --> B["Hello my name is Stéphane.<br/>I hope you're enjoying the course!"]

    classDef io fill:#4a86c8,stroke:#1f4e79,color:#fff
    class A,B io
```

- **音声をテキストに自動変換**する
- **自動音声認識（ASR: automatic speech recognition）**という**深層学習のプロセス**を使い、音声を高速かつ正確にテキスト化する
- **Redaction** により**個人を特定できる情報（PII）を自動で除去**できる
- 多言語音声向けに **Automatic Language Identification** をサポート
- ユースケース：
  - カスタマーサービスの通話の文字起こし
  - クローズドキャプションや字幕付けの自動化
  - メディア資産のメタデータを生成し、**完全に検索可能なアーカイブ**を作る

## Amazon Transcribe – 精度の向上

> 参照ページ: p.112

![Transcribe の精度向上：Custom Vocabularies と Custom Language（スライド p.112）](images/06_p112_transcribe_improving_accuracy.png)

- Transcribe が**ドメイン固有の用語や標準的でない用語**（技術用語、略語、専門用語など）を捉えられるようにする

| 機能 | 目的 | 内容 |
|---|---|---|
| **Custom Vocabularies** | **単語**のため | 特定の単語・フレーズ・ドメイン固有の用語を追加。**ブランド名や略語**に向く。発音などのヒントを与えて新しい単語の認識を向上 |
| **Custom Language Models** | **文脈**のため | 自社のドメイン固有テキストデータで Transcribe モデルを学習。**大量のドメイン固有音声**の文字起こしに向く。単語に関連する文脈を学習 |

- 注意：**最高の文字起こし精度を得るには両方を併用**する

## Transcribe – 有害性検出（Toxicity Detection）

> 参照ページ: p.113

- **ML ベース**の、**音声に基づく有害性検出**機能
- **音声の手がかり（トーンとピッチ）**と**テキストの手がかり**の両方を活用する

![Transcribe の Toxicity タブ（Transcription preview）と Toxicity Categories（スライド p.113）](images/06_p113_toxicity_detection.png)

| カテゴリ（画面例より） | 内容 |
|---|---|
| **Profanity** | 無礼・下品・不快な単語、フレーズ、略語を含む発話 |
| **Hate speech** | 人種・民族・性別・宗教・性的指向・能力・出身国などのアイデンティティに基づき、個人や集団を批判・侮辱・非難・非人間化する発話 |
| **Sexual** | 身体の部位・身体的特徴・性への直接的または間接的な言及により、性的な関心・行為・興奮を示す発話 |
| **Insults** | 卑下・屈辱・嘲笑・侮辱・軽視する言葉を含む発話。いじめ（bullying）ともラベル付けされる |
| **Violence or threat** | 個人や集団に苦痛・傷害・敵意を与えようとする脅しを含む発話 |
| **Graphic** | 視覚的に描写的で不快なほど生々しいイメージを使う発話。受け手の不快感を増すため意図的に冗長なことが多い |
| **Harassment or abusive** | 受け手の心理的な健康に影響を与えることを意図した発話。卑下や物扱いする言葉を含む |
