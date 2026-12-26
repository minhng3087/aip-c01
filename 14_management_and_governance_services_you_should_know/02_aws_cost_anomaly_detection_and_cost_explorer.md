# AWS Cost Anomaly Detection と AWS Cost Explorer

> 参照ページ: p.608–613

## AWS Cost Anomaly Detection

> 参照ページ: p.608

![AWS Cost Anomaly Detection の流れ（スライド p.608）](images/02_p608_cost_anomaly_detection_flow.png)

| 観点 | 内容 |
|---|---|
| **役割** | **ML を使って**コストと使用量を**継続的に監視**し、**通常と異なる支出（unusual spends）を検出**する |
| **検出の仕組み** | 利用者固有の**過去の支出パターンを学習**し、**一時的なコストの急増**や**継続的なコスト増加**を検出する。**しきい値を定義する必要はない** |
| **監視の対象** | AWS サービス、メンバーアカウント、**cost allocation tags**、**cost categories** |
| **レポート** | **根本原因分析（root-cause analysis）** 付きの異常検出レポートを送信する |
| **通知** | **個別のアラート**、または**日次 / 週次のサマリー**（**SNS** を使用） |

## AWS Cost Explorer

> 参照ページ: p.609–613

### Cost Explorer の基本

> 参照ページ: p.609

| 観点 | 内容 |
|---|---|
| **役割** | AWS のコストと使用量の推移を**可視化・把握・管理**する |
| **レポート** | コストと使用量のデータを分析する**カスタムレポート**を作成する |
| **分析の粒度** | 高いレベル（**全アカウントの合計**コストと使用量）での分析。または**月単位、時間単位、リソースレベル**の粒度 |
| **Savings Plan** | 請求額を下げるために、最適な **Savings Plan** を選ぶ |
| **予測** | 過去の使用量に基づいて、**最大 18 か月先**までの使用量を予測する |

### AWS サービス別の月次コスト

> 参照ページ: p.610

![Cost Explorer の月次コスト画面（スライド p.610）](images/02_p610_monthly_cost_by_service.png)

### 時間単位・リソースレベルのコスト

> 参照ページ: p.611

![Cost Explorer の時間単位・リソースレベル画面（スライド p.611）](images/02_p611_hourly_resource_level.png)

### Savings Plan

> 参照ページ: p.612

![Cost Explorer の Savings Plan 推奨画面（スライド p.612）](images/02_p612_savings_plan.png)

- Savings Plan は **Reserved Instances の代替**

### 使用量の予測

> 参照ページ: p.613

![Cost Explorer の使用量予測画面（スライド p.613）](images/02_p613_forecast_usage.png)
