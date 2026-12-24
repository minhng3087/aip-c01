# Amazon Q Apps

> 参照ページ: p.260–265（p.260–264 は前提となる Amazon Q Business）

## Amazon Q Business

> 参照ページ: p.260

![Employee が Amazon Q Business（Company's Internal Data）に質問する例（スライド p.260）](images/06_p260_q_business_overview.png)

| 観点 | 内容 |
|---|---|
| **種類** | 従業員向けの**フルマネージドな生成 AI アシスタント** |
| **根拠** | **自社のナレッジとデータ** |
| **できること** | 質問への回答、要約、コンテンツ生成、**タスクの自動化** |
| **定型アクションの実行** | 例：休暇申請の提出、会議招待の送信 |
| **基盤** | **Amazon Bedrock 上に構築**（ただし**基盤となる FM は選べない**） |

## Amazon Q Business の例

> 参照ページ: p.261

![社内ドキュメント（PDF）に基づいて Amazon Q Business が回答し、Sources を示す例（スライド p.261）](images/06_p261_q_business_example.png)

- 出典：https://aws.amazon.com/blogs/machine-learning/improve-productivity-when-processing-scanned-pdfs-using-amazon-q-business/

## Data Connectors と Plugins

> 参照ページ: p.262

![Amazon Q Business：Data Sources を Data Connectors でクロール、3rd Party Services に Plugins で接続（スライド p.262）](images/06_p262_q_business_data_connectors_plugins.png)

| 機能 | 内容 | 例 |
|---|---|---|
| **Data Connectors**（フルマネージド RAG） | **40 以上**の主要エンタープライズデータソースに接続 | Amazon S3、RDS、Aurora、WorkDocs、Microsoft 365、Salesforce、GDrive、Gmail、Slack、Sharepoint |
| **Plugins** | **サードパーティサービス**とやり取りできる | Jira、ServiceNow、Zendesk、Salesforce |
| **Custom Plugins**（Plugins の一種） | **API** を使って任意のサードパーティアプリに接続 | - |

## Amazon Q Business + IAM Identity Center

> 参照ページ: p.263

![Users ⇄ IAM Identity Center（外部 IdP と統合）、認証済みユーザーが Amazon Q Business に質問（スライド p.263）](images/06_p263_q_business_iam_identity_center.png)

| 観点 | 内容 |
|---|---|
| **認証** | ユーザーは **IAM Identity Center** で認証できる |
| **回答の範囲** | ユーザーが**アクセス権を持つドキュメントだけ**から生成 |
| **外部 Identity Provider（IdP）** | IAM Identity Center と構成できる。Google Login、Microsoft Active Directory など |

## Amazon Q Business：Admin Controls

> 参照ページ: p.264

![Blocked Topics（Gaming Consoles）に該当する質問が拒否される例（スライド p.264）](images/06_p264_q_business_admin_controls.png)

- **Admin controls == Guardrails**：組織のニーズに合わせて回答を制御・カスタマイズする

| 制御 | 内容 |
|---|---|
| **ブロック** | **特定の単語やトピック** |
| **回答の情報源** | **社内情報のみで回答**する（外部知識を使うのではなく） |
| **適用レベル** | **グローバルコントロール**と**トピックレベルのコントロール**（より細かいルール） |

## Amazon Q Apps（Q Business）

> 参照ページ: p.265

![Amazon Q Apps Creator と作成したアプリ（Document Editing Assistant）の画面（スライド p.265）](images/06_p265_q_apps_creator.png)

| 観点 | 内容 |
|---|---|
| **作り方** | **自然言語**を使って、**コーディングなし**で生成 AI アプリを作成できる |
| **データ** | **自社の社内データ**を活用する |
| **連携** | **plugins**（Jira など）も活用できる |

- 出典：https://aws.amazon.com/blogs/aws/amazon-q-business-now-generally-available-helps-boost-workforce-productivity-with-generative-ai/
