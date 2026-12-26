# AWS DataSync

> 参照ページ: p.621–623

## AWS DataSync の基本

> 参照ページ: p.621

- **大量のデータ**を移動するサービス

| 移動の経路 | エージェント |
|---|---|
| **オンプレミス / 他のクラウド**と AWS の間（NFS、SMB、HDFS、S3 API など） | **必要** |
| **AWS から AWS**（異なるストレージサービス間） | **不要** |

| 観点 | 内容 |
|---|---|
| **同期先** | **Amazon S3**（Glacier を含む**すべてのストレージクラス**）、**Amazon EFS**、**Amazon FSx**（Windows、Lustre、NetApp、OpenZFS など） |
| **スケジュール** | レプリケーションタスクを**毎時、毎日、毎週**でスケジュールできる |
| **権限とメタデータ** | **ファイルの権限とメタデータが保持される**（NFS POSIX、SMB など） |
| **帯域幅** | 1 つのエージェントタスクで **10 Gbps** を使用できる。**帯域幅の上限**を設定できる |

## NFS / SMB から AWS への転送

> 参照ページ: p.622

![NFS / SMB から AWS（S3、EFS、FSx など）への転送（スライド p.622）](images/01_p622_datasync_nfs_smb_to_aws.png)

## AWS ストレージサービス間の転送

> 参照ページ: p.623

![AWS ストレージサービス間の転送（スライド p.623）](images/01_p623_datasync_between_aws_storage.png)
