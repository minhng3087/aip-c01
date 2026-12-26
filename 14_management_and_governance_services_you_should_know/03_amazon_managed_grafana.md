# Amazon Managed Grafana

> 参照ページ: p.614–615

## Amazon Managed Grafana の基本

> 参照ページ: p.614

![Grafana のダッシュボード（スライド p.614）](images/03_p614_grafana_dashboard.png)

| 観点 | 内容 |
|---|---|
| **Grafana とは** | **メトリクスとログ**の**監視、可視化、アラート**に使われる、人気のある**オープンソース**のプラットフォーム |
| **ユーザー管理と権限** | **IAM Identity Center**（旧 AWS SSO）と **SAML** の両方、またはどちらか一方と統合する |
| **互換性** | Grafana の**プラグイン**と**アラート**に対応 |
| **運用** | **フルマネージド**、自動でスケールする |
| **暗号化** | **保管時と転送中**に暗号化される。**KMS** を使用できる |

## データソースとの統合

> 参照ページ: p.615

![CloudWatch データソースの画面（スライド p.615）](images/03_p615_grafana_data_sources.png)

| 分類 | データソース |
|---|---|
| **多くの AWS データソース** | **CloudWatch**、OpenSearch、Timestream、Athena、Redshift、**X-Ray**、**Amazon Managed Service for Prometheus（AMP）** |
| **Grafana が統合するその他すべて** | GitHub、Google、Azure、MySQL、Redis、JSON、OpenTelemetry など多数 |
