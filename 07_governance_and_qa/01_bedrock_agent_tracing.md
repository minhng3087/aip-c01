# Bedrock Agent Tracing

> 参照ページ: p.419

## Bedrock Agents Classic Tracing

> 参照ページ: p.419

- **すべての Agent のレスポンスに trace が含まれる**

| trace でわかること | 内容 |
|---|---|
| **「推論（reasoning）」のプロセス** | Agent がどのように推論したか |
| **Knowledge Bases** | どの Knowledge Bases にアクセスし、何が返ってきたか |
| **Action Groups** | Action Groups をどのように使ったか |
| **エラー** | エラーの詳細 |

## trace の種類

> 参照ページ: p.419

| trace の種類 | 内容 |
|---|---|
| **PreProcessing** | ユーザー入力の分類 |
| **Orchestration** | **Action Groups と Knowledge Bases** の呼び出し |
| **PostProcessing** | 最終レスポンスの収集 |
| **CustomOrchestration** | アクションの**順序の決定** |
| **RoutingClassifier** | リクエストをどのように**分類し、ルーティングしたか** |
| **Failure** | ステップが**失敗した理由** |
| **Guardrail** | **Guardrails が何をしたか** |

![orchestrationTrace の例（スライド p.419）](images/01_p419_orchestration_trace.png)
