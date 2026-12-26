# オーケストレーション：Step Functions を使う場面

> 参照ページ: p.661

## Step Functions が必要になる場面

> 参照ページ: p.661

![Step Functions による臨床向け生成 AI ワークフロー（スライド p.661）](images/03_p661_step_functions_clinical_workflow.png)

- **監査可能な状態遷移**（Auditable state transitions）
- **リトライと障害の分離**（Retry & failure isolation）
- **明示的な承認ステップ**（Explicit approval steps）
- **人間による承認**（Human approval）
- 注意: サーバーレスは便利だが、**Step Functions だけがサーバーレスの選択肢ではない**
- 出典（スライド記載）：[Orchestrating Clinical Generative AI Workflows Using AWS Step Functions](https://aws.amazon.com/blogs/industries/orchestrating-clinical-generative-ai-workflows-using-aws-step-functions)
