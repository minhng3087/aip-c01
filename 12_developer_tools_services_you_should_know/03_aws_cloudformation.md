# AWS CloudFormation

> 参照ページ: p.585–588

## CloudFormation とは

> 参照ページ: p.585

- AWS インフラを**宣言的に**記述する方法。あらゆるリソースが対象（**ほとんどのリソース**をサポート）
- 指定したリソースを、**正しい順序**で、**指定したとおりの構成**で作成する

```mermaid
flowchart TB
    subgraph T["CloudFormation テンプレートの記述例"]
        R1["security group が 1 つほしい"]
        R2["その security group を使う<br/>EC2 インスタンスが 2 つほしい"]
        R3["S3 バケットが 1 つほしい"]
        R4["これらのマシンの前に<br/>ロードバランサー（ELB）がほしい"]
        R1 ~~~ R2 ~~~ R3 ~~~ R4
    end
    T --> CF["AWS CloudFormation"]
    CF --> O["リソースを作成"]
    class CF mgmt
    classDef mgmt fill:#8C4FFF,stroke:#5a2fb3,color:#fff
```

※ スライドの文章から作成した図（スライドに図はありません）

## CloudFormation の利点

> 参照ページ: p.586–587

| 利点 | 内容 |
|---|---|
| **Infrastructure as code** | リソースを**手動で作成しない**ため、統制（control）の面で優れている |
| | インフラの変更は**コードを通じてレビュー**される |
| **コスト** | スタック内の各リソースに**識別子のタグ**が付くため、**スタックのコスト**を簡単に確認できる |
| | CloudFormation テンプレートを使って**リソースのコストを見積もれる** |
| | 節約戦略：Dev 環境で、テンプレートの**削除を午後 5 時、再作成を午前 8 時**に安全に自動化できる |
| **生産性** | クラウド上のインフラを**その場で破棄・再作成**できる |
| | テンプレートの**図を自動生成**できる |
| | **宣言的プログラミング**（順序やオーケストレーションを考える必要がない） |
| **車輪の再発明をしない** | Web 上の**既存のテンプレート**を活用する。ドキュメントも活用する |
| **（ほぼ）すべての AWS リソースをサポート** | このコースで扱うものはすべてサポートされている |
| | サポートされていないリソースには **custom resources** を使える |

## CloudFormation と Infrastructure Composer

> 参照ページ: p.588

- 例：WordPress の CloudFormation Stack
- すべての**リソース**と、コンポーネント間の**関係**を確認できる

![Infrastructure Composer で表示した WordPress の CloudFormation Stack（スライド p.588）](images/03_p588_infrastructure_composer.png)
