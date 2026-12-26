# AWS の CI/CD（CodePipeline・CodeBuild・CodeDeploy）

> 参照ページ: p.374–389

## AWS CodePipeline

> 参照ページ: p.374–377

### CodePipeline とは

> 参照ページ: p.374

- **CI/CD をオーケストレーション**するビジュアルワークフロー

| 種類 | 利用できるもの |
|---|---|
| **Source** | CodeCommit、ECR、S3、Bitbucket、GitHub |
| **Build** | CodeBuild、Jenkins、CloudBees、TeamCity |
| **Test** | CodeBuild、AWS Device Farm、サードパーティツールなど |
| **Deploy** | CodeDeploy、Elastic Beanstalk、CloudFormation、ECS、S3 など |
| **Invoke** | Lambda、Step Functions |

| ステージの特徴 | 内容 |
|---|---|
| **アクション** | 各ステージは**順次アクション**と**並列アクション**の一方または両方を持てる |
| **例** | Build → Test → Deploy → Load Testing → … |
| **手動承認（Manual approval）** | **どのステージにも**定義できる |

### CI/CD の技術スタック

> 参照ページ: p.375

![CI/CD の技術スタック（スライド p.375）](images/05_p375_cicd_technology_stack.png)

### Artifacts

> 参照ページ: p.376

![CodePipeline の artifacts の受け渡し（スライド p.376）](images/05_p376_codepipeline_artifacts.png)

- パイプラインの各ステージは **artifacts** を作成できる
- artifacts は **S3 バケットに保存**され、次のステージに渡される

### トラブルシューティング

> 参照ページ: p.377

| 課題 | 対策 |
|---|---|
| Pipeline / Action / Stage の**実行状態の変化**を捉えたい | **CloudWatch Events（Amazon EventBridge）**を使う。例：失敗したパイプラインやキャンセルされたステージのイベントを作成できる |
| ステージが失敗した | パイプラインは**停止**する。**コンソール**で情報を確認できる |
| パイプラインがアクションを実行できない | アタッチされた **IAM Service Role** に十分な IAM 権限（IAM Policy）があるか確認する |
| AWS API コールを監査したい | **AWS CloudTrail** を使える |

## AWS CodeBuild

> 参照ページ: p.378–382

### CodeBuild とは

> 参照ページ: p.378

| 観点 | 内容 |
|---|---|
| **種類** | **フルマネージドの継続的インテグレーション（CI）**サービス |
| **スケーリング** | 継続的にスケールする（サーバーの管理やプロビジョニングが不要で、**ビルドキューがない**） |
| **できること** | ソースコードのコンパイル、テストの実行、ソフトウェアパッケージの作成など |
| **位置づけ** | 他のビルドツール（例：**Jenkins**）の代替 |
| **料金** | コンピューティングリソースに対する**分単位の課金**（ビルド完了までの時間） |
| **Docker** | 内部で **Docker** を使い、**再現可能なビルド**を実現する。用意済みの Docker イメージを使うか、独自のカスタム Docker イメージを作成する |

| セキュリティ | 用途 |
|---|---|
| **KMS** | ビルド artifacts の暗号化 |
| **IAM** | CodeBuild の権限 |
| **VPC** | ネットワークセキュリティ |
| **AWS CloudTrail** | API コールのログ記録 |

### ビルドの設定と監視

> 参照ページ: p.379

| 観点 | 内容 |
|---|---|
| **Source** | CodeCommit、S3、Bitbucket、GitHub |
| **ビルド手順** | コードファイル **buildspec.yml**、またはコンソールで手動入力 |
| **出力ログ** | **Amazon S3** と **CloudWatch Logs** に保存できる |
| **ビルド統計の監視** | **CloudWatch Metrics** |
| **失敗したビルドの検知と通知** | **EventBridge** |
| **失敗の「しきい値」による通知** | **CloudWatch Alarms** |
| **Build Projects の定義場所** | **CodePipeline または CodeBuild** の中で定義できる |

### サポートされる環境

> 参照ページ: p.380

- Java、Ruby、Python、Go、Node.js、Android、.NET Core、PHP
- **Docker**：好きな環境を拡張できる

### CodeBuild の仕組み

> 参照ページ: p.381

![CodeBuild の仕組み（スライド p.381）](images/05_p381_codebuild_how_it_works.png)

### buildspec.yml

> 参照ページ: p.382

![buildspec.yml の例（スライド p.382）](images/05_p382_buildspec_example.png)

- **buildspec.yml** はコードの**ルート**に置くことが必須

| セクション | 項目 | 内容 |
|---|---|---|
| **env**（環境変数の定義） | **variables** | プレーンテキストの変数 |
| **env** | **parameter-store** | **SSM Parameter Store** に保存した変数 |
| **env** | **secrets-manager** | **AWS Secrets Manager** に保存した変数 |
| **phases**（実行するコマンドの指定） | **install** | ビルドに必要になる可能性がある依存関係のインストール |
| **phases** | **pre_build** | ビルド直前に実行する最後のコマンド |
| **phases** | **build** | **実際のビルドコマンド** |
| **phases** | **post_build** | 仕上げの処理（例：出力の zip 化） |
| **artifacts** | – | S3 にアップロードするもの（**KMS で暗号化**） |
| **cache** | – | 以降のビルドを高速化するために S3 にキャッシュするファイル（通常は依存関係） |

## AWS CodeDeploy

> 参照ページ: p.383–389

### CodeDeploy とは

> 参照ページ: p.383

![CodeDeploy による新バージョンのデプロイ（スライド p.383）](images/05_p383_codedeploy_versions.png)

| 観点 | 内容 |
|---|---|
| **役割** | アプリケーションの**デプロイを自動化**するサービス |
| **デプロイ先** | **EC2 インスタンス、オンプレミスサーバー、Lambda 関数、ECS サービス**に新しいバージョンをデプロイ |
| **ロールバック** | デプロイの失敗時、または **CloudWatch Alarm** のトリガー時に**自動ロールバック**できる |
| **制御** | 段階的なデプロイの制御 |
| **appspec.yml** | **デプロイの進め方を定義**するファイル |

### EC2 / オンプレミスプラットフォーム

> 参照ページ: p.384

- **EC2 インスタンスとオンプレミスサーバー**にデプロイできる
- **in-place** デプロイまたは **blue/green** デプロイを実行する
- ターゲットインスタンスで **CodeDeploy Agent** の実行が必須

| デプロイ速度 | 特徴 |
|---|---|
| **AllAtOnce** | **ダウンタイムが最も大きい** |
| **HalfAtATime** | キャパシティが **50%** 減る |
| **OneAtATime** | **最も遅い**が、**可用性への影響が最も小さい** |
| **Custom** | 割合（%）を自分で定義する |

### In-Place デプロイ

> 参照ページ: p.385

![In-Place デプロイ：Half At A Time（スライド p.385）](images/05_p385_in_place_half_at_a_time.png)

### Blue-Green デプロイ

> 参照ページ: p.386

![Blue-Green デプロイ（スライド p.386）](images/05_p386_blue_green_deployment.png)

### CodeDeploy Agent

> 参照ページ: p.387

![CodeDeploy Agent と必要な IAM 権限（スライド p.387）](images/05_p387_codedeploy_agent.png)

| 観点 | 内容 |
|---|---|
| **前提条件** | EC2 インスタンスで **CodeDeploy Agent が動作していること**が必須 |
| **インストールと更新** | **Systems Manager** を使っていれば自動でインストール・更新できる |
| **権限** | デプロイバンドルを取得するため、EC2 インスタンスに **Amazon S3 へアクセスする十分な権限**が必須 |

### Lambda プラットフォームと ECS プラットフォーム

> 参照ページ: p.388–389

![CodeDeploy による Lambda エイリアスのトラフィック移行（スライド p.388）](images/05_p388_lambda_traffic_shift.png)

![CodeDeploy による ECS の Blue-Green デプロイ（スライド p.389）](images/05_p389_ecs_blue_green.png)

| 観点 | Lambda | ECS |
|---|---|---|
| **自動化を支援する対象** | **Lambda エイリアス**のトラフィック移行 | 新しい **ECS Task Definition** のデプロイ |
| **特徴** | **SAM フレームワーク**に統合されている | **Blue/Green デプロイのみ**。Application Load Balancer が必須 |
| **Linear**（N 分ごとにトラフィックを増やし 100% にする） | LambdaLinear10PercentEvery3Minutes、LambdaLinear10PercentEvery10Minutes | ECSLinear10PercentEvery3Minutes、ECSLinear10PercentEvery10Minutes |
| **Canary**（X% を試してから 100% にする） | LambdaCanary10Percent5Minutes、LambdaCanary10Percent30Minutes | ECSCanary10Percent5Minutes、ECSCanary10Percent30Minutes |
| **AllAtOnce** | 即時 | 即時 |
