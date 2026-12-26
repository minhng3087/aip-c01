# AWS CDK

> 参照ページ: p.576–580

## AWS Cloud Development Kit（CDK）とは

> 参照ページ: p.576

| 観点 | 内容 |
|---|---|
| **役割** | **使い慣れたプログラミング言語**でクラウドインフラを定義する |
| **対応言語** | JavaScript/TypeScript、Python、Java、.NET |
| **constructs** | CDK に含まれる**高レベルのコンポーネント** |
| **デプロイの仕組み** | コードは **CloudFormation テンプレート（JSON/YAML）** に「コンパイル」される |
| **利点** | そのため、**インフラとアプリケーションのランタイムコードを一緒にデプロイできる** |
| **特に適した対象** | **Lambda 関数**、**ECS / EKS の Docker コンテナ** |

![CDK のコード例（スライド p.576）](images/01_p576_cdk_code_example.png)

## CDK の処理の流れ

> 参照ページ: p.577

![CDK から CloudFormation までの流れ（スライド p.577）](images/01_p577_cdk_diagram.png)

## CDK と SAM の比較

> 参照ページ: p.578

| 観点 | SAM | CDK |
|---|---|---|
| **対象** | **サーバーレスに特化** | **すべての AWS サービス** |
| **記述方法** | **JSON または YAML** でテンプレートを**宣言的に**記述 | **プログラミング言語**（JavaScript/TypeScript、Python、Java、.NET）でインフラを記述 |
| **適した場面** | **Lambda をすぐに使い始める**のに最適 | – |
| **CloudFormation** | 利用する | 利用する |

## CDK と SAM の組み合わせ

> 参照ページ: p.579

- **SAM CLI** を使って、CDK アプリを**ローカルでテスト**できる
- 注意: 先に **`cdk synth`** を実行することが必須

![CDK アプリを SAM CLI でローカルテストする流れ（スライド p.579）](images/01_p579_cdk_sam.png)

## CDK ハンズオンの構成

> 参照ページ: p.580

![CDK ハンズオンの構成（スライド p.580）](images/01_p580_cdk_hands_on.png)
