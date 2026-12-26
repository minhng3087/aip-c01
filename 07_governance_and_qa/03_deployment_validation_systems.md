# デプロイ検証システム（Deployment Validation Systems）

> 参照ページ: p.431

## デプロイ検証で考慮すること

> 参照ページ: p.431

```mermaid
flowchart TB
    V["デプロイ検証"] --> A["合成ユーザーワークフロー<br/>（Synthetic user workflows）"]
    V --> B["AI 固有の出力検証"]
    V --> C["レスポンスの一貫性の確認"]
```

※ スライドの文章から作成した図（スライドに図はありません）

### 合成ユーザーワークフロー（Synthetic user workflows）

> 参照ページ: p.431

| 課題 | 対策 |
|---|---|
| 生成 AI は**非決定的**なため、**ユニットテストでは不十分なことが多い** | アプリケーションの**エンドツーエンドの利用をシミュレート**する。**デプロイの前と後**に実施する |

| 役立つツール | 用途 |
|---|---|
| **CloudWatch synthetic monitoring（canaries）**、**Step Functions**、**EventBridge**、**Lambda** | – |
| **S3 / Athena** | 結果の保存 |
| **QuickSight** | 結果の分析 |

### AI 固有の出力検証

> 参照ページ: p.431

| 観点 | 内容 |
|---|---|
| **測定するもの** | **ハルシネーション（hallucination）率、semantic drift、faithfulness（忠実性）、コンプライアンス**など |
| **AWS の機能** | **Bedrock Model Evaluations** で測定できる |
| **自作する場合** | **Lambda + Step Functions** で独自に構築することもできる |

### レスポンスの一貫性の確認

> 参照ページ: p.431

- できる最善策は、テスト用プロンプトデータセットに対して**スタイルが一貫し、回答が似ている**ことを確認すること
- **ばらつきが許容範囲内**に収まっているかをテストする
