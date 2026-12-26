# AWS IAM（ユーザー・グループ・ポリシー・MFA・ロール）

> 参照ページ: p.476–484

## IAM 入門：ユーザー、グループ、ポリシー（IAM Introduction: Users, Groups, Policies）

> 参照ページ: p.476–477

### ユーザーとグループ

> 参照ページ: p.476

![IAM のユーザーとグループの関係（スライド p.476）](images/03_p476_users_and_groups.png)

| 項目 | 内容 |
|---|---|
| **IAM** | Identity and Access Management。**グローバルサービス** |
| **Root account** | デフォルトで作成される。**使用も共有もすべきではない** |
| **Users** | 組織内の人。**グループにまとめられる** |
| **Groups** | **ユーザーだけ**を含められる。**他のグループは含められない** |
| **所属のルール** | ユーザーはグループに**所属しなくてもよい**。**複数のグループに所属**することもできる |

### 権限（Permissions）

> 参照ページ: p.477

| 観点 | 内容 |
|---|---|
| **ポリシー（policies）** | **JSON ドキュメント**。**ユーザーまたはグループ**に割り当てられる |
| **役割** | ユーザーの**権限**（permissions）を定義する |
| **最小権限の原則** | ユーザーに**必要以上の権限を与えない** |

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": "ec2:Describe*",
            "Resource": "*"
        },
        {
            "Effect": "Allow",
            "Action": "elasticloadbalancing:Describe*",
            "Resource": "*"
        },
        {
            "Effect": "Allow",
            "Action": [
                "cloudwatch:ListMetrics",
                "cloudwatch:GetMetricStatistics",
                "cloudwatch:Describe*"
            ],
            "Resource": "*"
        }
    ]
}
```

## IAM ポリシー（IAM Policies）

> 参照ページ: p.478–479

### ポリシーの継承（IAM Policies inheritance）

> 参照ページ: p.478

![IAM ポリシーの継承（スライド p.478）](images/03_p478_policies_inheritance.png)

### ポリシーの構造（IAM Policies Structure）

> 参照ページ: p.479

![IAM ポリシーの構造の例（スライド p.479）](images/03_p479_policy_structure.png)

| ポリシーの要素 | 内容 | 必須 / 任意 |
|---|---|---|
| **Version** | ポリシー言語のバージョン。**常に `2012-10-17`** を含める | – |
| **Id** | ポリシーの識別子 | 任意 |
| **Statement** | 1 つ以上の個別のステートメント | **必須** |

| Statement の要素 | 内容 | 必須 / 任意 |
|---|---|---|
| **Sid** | ステートメントの識別子 | 任意 |
| **Effect** | アクセスを許可するか拒否するか（**Allow / Deny**） | – |
| **Principal** | このポリシーの適用先となる**アカウント / ユーザー / ロール** | – |
| **Action** | このポリシーが許可または拒否する**アクションのリスト** | – |
| **Resource** | アクションの適用先となる**リソースのリスト** | – |
| **Condition** | このポリシーが有効になる**条件** | 任意 |

## IAM MFA

> 参照ページ: p.480–483

### パスワードポリシー（Password Policy）

> 参照ページ: p.480

- 強力なパスワード = アカウントのセキュリティが高まる

| 設定できる項目 | 内容 |
|---|---|
| **最小の長さ** | パスワードの最小文字数を設定する |
| **文字の種類** | 特定の種類を必須にする：**大文字、小文字、数字、英数字以外の文字** |
| **ユーザー自身による変更** | **すべての IAM ユーザー**に、自分のパスワードの変更を許可する |
| **有効期限（password expiration）** | 一定期間の経過後に、パスワードの変更を必須にする |
| **再利用の防止** | パスワードの再利用を防ぐ |

### 多要素認証（Multi Factor Authentication - MFA）

> 参照ページ: p.481

```mermaid
flowchart LR
    subgraph AL["Alice"]
        P["Password"] ---|"+"| M["MFA"]
    end
    AL --> S["Successful login"]
```

| 観点 | 内容 |
|---|---|
| **必要な理由** | ユーザーはアカウントにアクセスでき、**設定の変更やリソースの削除ができる可能性がある** |
| **保護したい対象** | **Root Accounts と IAM ユーザー** |
| **MFA の構成** | **知っている**パスワード + **所有している**セキュリティデバイス |
| **主な利点** | パスワードが盗まれたりハッキングされたりしても、**アカウントは侵害されない** |

### AWS で使える MFA デバイス

> 参照ページ: p.482–483

| デバイスの種類 | 製品 / 提供元 | 特徴 |
|---|---|---|
| **Virtual MFA device** | Google Authenticator（スマートフォンのみ）、Authy（スマートフォンのみ） | **1 台のデバイスで複数のトークン**に対応 |
| **Universal 2nd Factor（U2F）Security Key** | YubiKey（Yubico 社、サードパーティ） | **1 つのセキュリティキーで複数の root ユーザーと IAM ユーザー**に対応 |
| **Hardware Key Fob MFA Device** | Gemalto（サードパーティ） | – |
| **Hardware Key Fob MFA Device for AWS GovCloud (US)** | SurePassID（サードパーティ） | – |

## IAM ロール（IAM Roles）

> 参照ページ: p.484

### サービス用の IAM ロール（IAM Roles for Services）

> 参照ページ: p.484

![EC2 インスタンスの IAM ロール（スライド p.484）](images/03_p484_iam_role_for_ec2.png)

| 観点 | 内容 |
|---|---|
| **必要な理由** | 一部の AWS サービスは、**利用者に代わって**アクションを実行する必要がある |
| **方法** | **IAM ロール**を使って AWS サービスに**権限**を割り当てる |
| **よく使うロール** | EC2 Instance Roles、Lambda Function Roles、CloudFormation 用のロール |
