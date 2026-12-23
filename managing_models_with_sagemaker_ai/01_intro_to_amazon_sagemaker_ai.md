# Amazon SageMaker AI 入門（Intro to Amazon SageMaker AI）

> 参照ページ: p.307

## 機械学習ワークフロー全体を扱う SageMaker

> 参照ページ: p.307

```mermaid
flowchart LR
    F["データの取得・クレンジング・準備<br/>（Fetch, clean, and prepare data）"] --> T["モデルのトレーニングと評価<br/>（Train and evaluate a model）"]
    T --> D["モデルのデプロイと本番での結果評価<br/>（Deploy model, evaluate results in production）"]
    D --> F
```

- SageMaker は**機械学習（ML）ワークフロー全体**を扱えるように作られている
  - **データの取得・クレンジング・準備**
  - **モデルのトレーニングと評価**
  - **モデルのデプロイ**と**本番環境での結果の評価**
