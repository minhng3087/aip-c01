# AWS IAM Identity Center

> 参照ページ: p.485–489

## AWS IAM Identity Center とは

> 参照ページ: p.485

- **AWS Single Sign-On の後継**

| 観点 | 内容 |
|---|---|
| **役割** | **1 回のログイン**（シングルサインオン）で、下記のすべてにアクセスできる |
| **ログイン先** | **AWS Organizations 内の AWS アカウント**、ビジネスクラウドアプリケーション（Salesforce、Box、Microsoft 365 など）、**SAML2.0** 対応アプリケーション、EC2 Windows インスタンス |
| **ID プロバイダー（Identity providers）** | IAM Identity Center の**組み込み ID ストア**、またはサードパーティ（**Active Directory（AD）**、OneLogin、Okta など） |

## ログインの流れ（Login Flow）

> 参照ページ: p.486

![AWS IAM Identity Center のログインの流れ（スライド p.486）](images/04_p486_login_flow.png)

## 全体構成

> 参照ページ: p.487

![AWS IAM Identity Center の全体構成（スライド p.487）](images/04_p487_identity_center_overview.png)

## Organizations での Permission Set の割り当て

> 参照ページ: p.488

![AWS Organization での Permission Set の割り当て例（スライド p.488）](images/04_p488_permission_set_assignment.png)

## きめ細かな権限と割り当て（Fine-grained Permissions and Assignments）

> 参照ページ: p.489

![Permission Sets と IAM ロールの関係（スライド p.489）](images/04_p489_fine_grained_permissions.png)

| 機能 | 内容 |
|---|---|
| **Multi-Account Permissions** | AWS Organization 内の**複数の AWS アカウント**へのアクセスを管理する |
| **Permission Sets**（Multi-Account Permissions の要素） | 1 つ以上の **IAM ポリシーの集まり**。ユーザーとグループに割り当てて、AWS へのアクセスを定義する |
| **Application Assignments** | 多くの **SAML 2.0** ビジネスアプリケーション（Salesforce、Box、Microsoft 365 など）への SSO アクセス。必要な **URL、証明書、メタデータ**を提供する |
| **Attribute-Based Access Control（ABAC）** | IAM Identity Center の ID ストアに保存された**ユーザー属性**（コストセンター、役職、ロケールなど）に基づく、きめ細かな権限<br/>用途：**権限を一度だけ定義**し、その後は**属性を変更する**ことで AWS へのアクセスを変更する |
