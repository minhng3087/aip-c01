# AWS Well-Architected Tool：Generative AI Lens

> 参照ページ: p.73–74

## Generative AI Lens とは

> 参照ページ: p.73

| 観点 | 内容 |
|---|---|
| **内容** | **生成 AI の概要とベストプラクティス** |
| **試験での扱い** | **必ず目を通すべき**（宿題）。内容はコースで扱っているが、**試験はこれを明示的に参照**している |
| **URL** | https://docs.aws.amazon.com/wellarchitected/latest/generative-ai-lens/generative-ai-lens.html |
| **Well-Architected Framework との関係** | 生成 AI を「**6 つの柱（six pillars）**」に整合させる |

| 6 つの柱 |
|---|
| **Operational Excellence**（運用上の優秀性） |
| **Security**（セキュリティ） |
| **Reliability**（信頼性） |
| **Performance Efficiency**（パフォーマンス効率） |
| **Cost Optimization**（コスト最適化） |
| **Sustainability**（持続可能性） |

## 生成 AI ライフサイクル（The Generative AI Lifecycle）

> 参照ページ: p.74

```mermaid
flowchart TB
    A["Scoping"] --> B["Model Selection"]
    B --> C["Model Customization"]
    C --> D["Development Integration"]
    D --> E["Deployment"]
    E --> F["Continuous Improvement"]
    F --> A
```
