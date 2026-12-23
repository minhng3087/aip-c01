# 特定のユースケースに向けた最適化（Optimizing for Specific Use Cases）

> 参照ページ: p.298

## パラメータ調整と A/B テスト

> 参照ページ: p.298

```mermaid
flowchart LR
    T["パラメータの変更"] --> AB["A/B テスト"]
    AB --> BE["Bedrock Evaluations"]
    AB --> CE["CloudWatch Evidently"]
    class BE ml
    class CE mgmt
    classDef ml fill:#01A88D,stroke:#016b5a,color:#fff
    classDef mgmt fill:#8C4FFF,stroke:#5a2fb3,color:#fff
```

※ スライドの文章から作成した図（スライドに図はありません）

- モデルごとに、調整できる**パラメータは異なる**
- 変更の評価には **A/B テスト**を使う
  - **Bedrock Evaluations**
  - **CloudWatch Evidently**
- よく使うパラメータ：

| パラメータ | 内容 |
|---|---|
| **Temperature** | レスポンスの**ランダムさ**の量（0 = ランダムでない、1 = 「創造的」） |
| **Top_p** | 「**Nucleus sampling**」：トークン候補の**確率のしきい値**（**これか temperature のどちらか**を指定する） |
| **Top_k** | サンプリング対象とする**トークン候補の数** |
