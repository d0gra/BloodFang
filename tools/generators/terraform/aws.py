import sys
import os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import check, plain, write, RULES, MAP

T = True
CMK = '\\bkms_(master_)?key(_id|_arn|_name)?\\s*=|\\bencryption_key\\s*=|\\bkey_arn\\s*=|\\bkms_key\\s*='
ENC_MSG = "$SINK is encrypted with an AWS-managed key or not at all, so you cannot control, audit or revoke access to the key."
ENC_FIX = "Set kms_key_id (or the resource's KMS setting) to a customer-managed key."

check("tf.aws.cmk-missing", "A resource is not encrypted with a customer-managed KMS key", "low", [311, 320],
      ["aws_backup_vault", "aws_cloudtrail", "aws_cloudwatch_log_group", "aws_codebuild_project", "aws_docdb_cluster",
       "aws_ebs_snapshot_copy", "aws_ebs_volume", "aws_efs_file_system", "aws_emr_security_configuration",
       "aws_fsx_lustre_file_system", "aws_fsx_ontap_file_system", "aws_fsx_windows_file_system",
       "aws_imagebuilder_component", "aws_kinesis_stream", "aws_kinesis_video_stream",
       "aws_opensearchserverless_security_policy", "aws_redshift_cluster", "aws_s3_object", "aws_s3_bucket_object",
       "aws_s3_object_copy", "aws_sagemaker_domain", "aws_timestreamwrite_database", "aws_secretsmanager_secret",
       "aws_sns_topic"],
      ENC_MSG, ENC_FIX, missing=[CMK, "\\bconfiguration\\s*=\\s*jsonencode\\([^)]*KMS"],
      good_line='kms_key_id = aws_kms_key.main.arn', conf="low",
      semgrep=[r"^terraform/aws/.*::aws-(backup-vault-unencrypted|cloudtrail-encrypted-with-cmk|cloudwatch-log-group-unencrypted|codebuild-project-unencrypted|docdb-encrypted-with-cmk|ebs-snapshot-encrypted-with-cmk|ebs-volume-encrypted-with-cmk|efs-filesystem-encrypted-with-cmk|emr-encrypted-with-cmk|fsx-.*-encrypted-with-cmk|imagebuilder-component-encrypted-with-cmk|kinesis-stream-encrypted-with-cmk|kinesis-video-stream-encrypted-with-cmk|opensearchserverless-encrypted-with-cmk|redshift-cluster-encrypted-with-cmk|s3-bucket-object-encrypted-with-cmk|s3-object-copy-encrypted-with-cmk|sagemaker-domain-encrypted-with-cmk|timestream-database-encrypted-with-cmk|secretsmanager-secret-unencrypted|sns-topic-unencrypted)$"])

check("tf.aws.athena-encryption", "An Athena workgroup or database is unencrypted or lets clients turn encryption off", "medium", [311],
      ["aws_athena_workgroup", "aws_athena_database"],
      "$SINK stores query results without encryption, or lets clients override the workgroup's encryption.",
      "Add encryption_configuration and set enforce_workgroup_configuration = true.",
      bad="enforce_workgroup_configuration\\s*=\\s*false", missing="encryption_configuration",
      good_line="encryption_configuration { encryption_option = \"SSE_KMS\" }",
      semgrep=[r"^terraform/aws/.*::aws-athena-(client-can-disable-workgroup-encryption|database-unencrypted|workgroup-unencrypted)$",
               r"^terraform/aws/.*::missing-athena-workgroup-encryption$"])

check("tf.aws.old-tls", "A CloudFront, API Gateway, load balancer or search domain allows old TLS", "high", [326, 327],
      ["aws_cloudfront_distribution", "aws_api_gateway_domain_name", "aws_lb_listener", "aws_alb_listener",
       "aws_elasticsearch_domain", "aws_opensearch_domain"],
      "$SINK allows TLS 1.0 or 1.1, which have known weaknesses.",
      "Use a TLS 1.2+ policy, such as TLSv1.2_2021, TLS_1_2 or ELBSecurityPolicy-TLS13-1-2-2021-06.",
      bad=['minimum_protocol_version\\s*=\\s*"(SSLv3|TLSv1|TLSv1_2016|TLSv1\\.1_2016)"',
           'security_policy\\s*=\\s*"TLS_1_0"',
           'ssl_policy\\s*=\\s*"ELBSecurityPolicy-(2015-05|2016-08|TLS-1-0-2015-04|TLS-1-1-2017-01)"',
           'tls_security_policy\\s*=\\s*"Policy-Min-TLS-1-0-2019-07"'],
      bad_line='minimum_protocol_version = "TLSv1"', good_line='minimum_protocol_version = "TLSv1.2_2021"',
      conf="high",
      semgrep=[r"^terraform/aws/.*::aws-insecure-cloudfront-distribution-tls-version$",
               r"^terraform/aws/.*::aws-insecure-api-gateway-tls-version$",
               r"^terraform/aws/.*::insecure-load-balancer-tls-version$",
               r"^terraform/aws/.*::aws-elasticsearch-insecure-tls-version$"])

check("tf.aws.log-retention-missing", "A CloudWatch log group keeps logs with no retention set", "low", [400, 779],
      ["aws_cloudwatch_log_group"], "$SINK has no retention_in_days, so logs are kept forever and costs grow.",
      "Set retention_in_days.", missing="retention_in_days\\s*=", good_line="retention_in_days = 90",
      semgrep=[r"::aws-cloudwatch-log-group-no-retention$"])

check("tf.aws.codebuild-artifacts-unencrypted", "CodeBuild artifacts are not encrypted", "medium", [311],
      ["aws_codebuild_project"], "$SINK turns artifact encryption off.", "Remove encryption_disabled = true.",
      bad="encryption_disabled\\s*=\\s*true", bad_line="encryption_disabled = true", good_line="encryption_disabled = false",
      conf="high", semgrep=[r"::aws-codebuild-(project-)?artifacts-unencrypted$"])

check("tf.aws.config-aggregator-regions", "An AWS Config aggregator does not cover all regions", "low", [778],
      ["aws_config_configuration_aggregator"], "$SINK misses changes made in regions it does not watch.",
      "Set all_regions = true.", missing="all_regions\\s*=\\s*true", good_line="all_regions = true",
      semgrep=[r"::aws-config-aggregator-not-all-regions$"])

check("tf.aws.rds-logging", "A database does not export logs", "low", [778],
      ["aws_db_instance"], "$SINK sends no logs to CloudWatch, so attacks on the database leave no trace.",
      "Set enabled_cloudwatch_logs_exports.", missing="enabled_cloudwatch_logs_exports\\s*=",
      good_line='enabled_cloudwatch_logs_exports = ["audit", "error"]', semgrep=[r"::aws-db-instance-no-logging$"])

check("tf.aws.docdb-audit-logs", "DocumentDB audit logging is off", "low", [778],
      ["aws_docdb_cluster_parameter_group"], "$SINK does not turn on audit_logs.",
      "Add a parameter named audit_logs with value enabled.", missing='"audit_logs"',
      good_line='parameter { name = "audit_logs" value = "enabled" }', semgrep=[r"::aws-documentdb-auditing-disabled$"])

check("tf.aws.storage-unencrypted", "Storage is created without encryption at rest", "high", [311],
      ["aws_docdb_cluster", "aws_ebs_volume", "aws_rds_cluster", "aws_neptune_cluster"],
      "$SINK stores data unencrypted on disk.", "Set storage_encrypted = true (encrypted = true for EBS).",
      missing="(storage_encrypted|encrypted)\\s*=\\s*true", good_line="encrypted = true", sample_type="aws_ebs_volume",
      semgrep=[r"::aws-(documentdb-storage-unencrypted|ebs-volume-unencrypted)$"])

check("tf.aws.ebs-default-encryption-off", "Default EBS encryption is turned off", "high", [311],
      ["aws_ebs_encryption_by_default"], "$SINK turns off encryption for new EBS volumes in the account.",
      "Set enabled = true.", bad="enabled\\s*=\\s*false", bad_line="enabled = false", good_line="enabled = true",
      conf="high", semgrep=[r"::aws-ebs-unencrypted$"])

check("tf.aws.dynamodb-protection", "A DynamoDB table lacks point-in-time recovery or encryption settings", "low", [311, 693],
      ["aws_dynamodb_table"], "$SINK has no point-in-time recovery or no server-side encryption block.",
      "Add point_in_time_recovery { enabled = true } and server_side_encryption { enabled = true }.",
      missing="point_in_time_recovery\\s*\\{[^}]*enabled\\s*=\\s*true[\\s\\S]*server_side_encryption|server_side_encryption[\\s\\S]*point_in_time_recovery\\s*\\{[^}]*enabled\\s*=\\s*true",
      good_line="point_in_time_recovery { enabled = true }\n  server_side_encryption { enabled = true }",
      semgrep=[r"::aws-dynamodb-(point-in-time-recovery-disabled|table-unencrypted)$"])

check("tf.aws.public-ip", "An instance or subnet gets a public IP address", "medium", [284, 200],
      ["aws_instance", "aws_launch_template", "aws_subnet", "aws_default_subnet"],
      "$SINK gives machines public IP addresses, which exposes them to the internet.",
      "Leave public IPs off and reach instances through a load balancer or bastion.",
      bad=["associate_public_ip_address\\s*=\\s*true", "map_public_ip_on_launch\\s*=\\s*true"],
      bad_line="associate_public_ip_address = true", good_line="associate_public_ip_address = false", conf="high",
      semgrep=[r"::aws-ec2-has-public-ip$", r"::aws-subnet-has-public-ip-address$"])

check("tf.aws.launch-config-unencrypted", "A launch configuration's disks are not encrypted", "medium", [311],
      ["aws_launch_configuration"], "$SINK creates instances whose block devices are unencrypted.",
      "Set encrypted = true in root_block_device and ebs_block_device.", missing="encrypted\\s*=\\s*true",
      good_line="root_block_device { encrypted = true }",
      semgrep=[r"::aws-ec2-launch-configuration-(ebs|root)-block-device-unencrypted$"])

check("tf.aws.imdsv1", "Instances allow the old metadata service (IMDSv1)", "high", [918, 1390],
      ["aws_instance", "aws_launch_template", "aws_launch_configuration"],
      "$SINK does not require session tokens for instance metadata, so SSRF bugs can steal its credentials.",
      "Add metadata_options { http_tokens = \"required\" }.", missing='http_tokens\\s*=\\s*"required"',
      good_line='metadata_options { http_tokens = "required" }',
      semgrep=[r"::aws-ec2-launch-template-metadata-service-v1-enabled$", r"::aws-ec2-imdsv1-optional$"])

check("tf.aws.sg-open-ingress", "A security group or network ACL allows traffic from the whole internet", "high", [284],
      ["aws_security_group_rule", "aws_vpc_security_group_ingress_rule", "aws_network_acl_rule"],
      "$SINK opens a port to 0.0.0.0/0 or ::/0.", "Allow only the addresses that need access.",
      bad=['(cidr_blocks|ipv6_cidr_blocks)\\s*=\\s*\\[[^\\]]*"([0-9.]+/0|::/0)"',
           '(cidr_ipv4|cidr_block)\\s*=\\s*"[0-9.]+/0"', '(cidr_ipv6|ipv6_cidr_block)\\s*=\\s*"::/0"'],
      bad_line='cidr_blocks = ["0.0.0.0/0"]', good_line='cidr_blocks = ["10.0.0.0/8"]',
      semgrep=[r"::aws-ec2-security-group-allows-public-ingress$", r"::aws-network-acl-allows-public-ingress$"])

check("tf.aws.sg-inline-open-ingress", "An inline ingress block allows traffic from the whole internet", "high", [284],
      ['ingress\\s*'], "$SINK opens a port to 0.0.0.0/0 or ::/0.", "Allow only the addresses that need access.",
      bad=['(cidr_blocks|ipv6_cidr_blocks)\\s*=\\s*\\[[^\\]]*"([0-9.]+/0|::/0)"', 'cidr_block\\s*=\\s*"0\\.0\\.0\\.0/0"'],
      bad_line='ingress { cidr_blocks = ["0.0.0.0/0"] }', good_line='ingress { cidr_blocks = ["10.0.0.0/8"] }',
      sample_type="aws_security_group", kind="resource")

check("tf.aws.nacl-all-ports", "A network ACL rule allows every protocol and port", "medium", [284],
      ["aws_network_acl_rule"], "$SINK allows all protocols and ports.", "Allow only the protocols and ports you need.",
      bad='protocol\\s*=\\s*"(-1|all)"', bad_line='protocol = "-1"', good_line='protocol = "tcp"',
      semgrep=[r"::aws-network-acl-allows-all-ports$"])

check("tf.aws.sg-rule-description", "A security group rule has no description", "low", [710],
      ["aws_security_group_rule"], "$SINK has no description, so reviewers cannot tell why the port is open.",
      "Add a description.", missing="description\\s*=", good_line='description = "HTTPS from the office"',
      semgrep=[r"::aws-ec2-security-group-rule-missing-description$"])

check("tf.aws.ecr-settings", "An ECR repository does not scan images or allows tag overwrites", "low", [1104, 345],
      ["aws_ecr_repository"], "$SINK lacks scan_on_push or IMMUTABLE tags, so vulnerable or replaced images go unnoticed.",
      "Add image_scanning_configuration { scan_on_push = true } and image_tag_mutability = \"IMMUTABLE\".",
      missing='scan_on_push\\s*=\\s*true[\\s\\S]*IMMUTABLE|IMMUTABLE[\\s\\S]*scan_on_push\\s*=\\s*true',
      good_line='image_tag_mutability = "IMMUTABLE"\n  image_scanning_configuration { scan_on_push = true }',
      semgrep=[r"::aws-ecr-(image-scanning-disabled|mutable-image-tags|image-scan-on-push)$"])

plain("tf.aws.policy-any-principal", "A resource policy allows any principal", "high", [284, 732],
      ['"Principal"\\s*:\\s*"\\*"', 'Principal\\s*=\\s*"\\*"', 'Principal\\s*=\\s*\\{\\s*AWS\\s*=\\s*"\\*"', '"Principal"\\s*:\\s*\\{\\s*"AWS"\\s*:\\s*"\\*"', 'identifiers\\s*=\\s*\\["\\*"\\]'],
      "$SINK lets anyone, in any AWS account, use the resource.",
      "Name the accounts or roles that need access, or add a condition such as aws:SourceAccount.",
      '      "Principal": "*",',
      '      "Principal": { "AWS": "arn:aws:iam::111122223333:root" },',
      semgrep=[r"::aws-(ecr-repository-wildcard-principal|glacier-vault-any-principal|kms-key-wildcard-principal|sqs-queue-policy-wildcard-principal)$",
               r"^terraform/aws/.*::wildcard-assume-role$", r"^json/aws/.*::wildcard-assume-role$",
               r"^json/aws/.*::public-s3-policy-statement$"])

plain("tf.aws.policy-any-action", "A policy allows every action", "high", [732, 269],
      ['"Action"\\s*:\\s*"\\*"', '\\bAction\\s*=\\s*"\\*"', '\\bAction\\s*=\\s*"[a-z0-9-]+:\\*"', '"Action"\\s*:\\s*"[a-z0-9-]+:\\*"', 'actions\\s*=\\s*\\["\\*"\\]', '"Action"\\s*:\\s*\\[\\s*"\\*"'],
      "$SINK grants every action, far more than any workload needs.", "List the actions the role needs.",
      '      "Action": "*",',
      '      "Action": "s3:GetObject",',
      semgrep=[r"::aws-sqs-queue-policy-wildcard-action$", r"::aws-iam-admin-policy(-ssoadmin)?$", r"::no-iam-(admin-privileges|star-actions)$"])

plain("tf.aws.iam-risky-actions", "A policy grants actions that expose credentials, data or privilege escalation", "high", [269, 732],
      ['"iam:(CreateAccessKey|CreateLoginProfile|UpdateLoginProfile|AttachUserPolicy|AttachRolePolicy|AttachGroupPolicy)"',
       '"iam:(PutUserPolicy|PutRolePolicy|PutGroupPolicy|CreatePolicyVersion|SetDefaultPolicyVersion|PassRole)"',
       '"iam:(UpdateAssumeRolePolicy|AddUserToGroup|CreateServiceLinkedRole|UpdateAccessKey)"',
       '"(sts:GetFederationToken|ecr:GetAuthorizationToken|redshift:GetClusterCredentials|sso:GetRoleCredentials)"',
       '"(s3:GetObject|ssm:GetParameters?|secretsmanager:GetSecretValue|kms:Decrypt|rds:CopyDBSnapshot)"',
       '"(s3:PutBucketPolicy|s3:PutBucketAcl|kms:PutKeyPolicy|ecr:SetRepositoryPolicy|lambda:AddPermission|sqs:SetQueueAttributes|sns:SetTopicAttributes|glacier:SetVaultAccessPolicy)"',
       '"(lambda:CreateFunction|lambda:UpdateFunctionCode|ec2:RunInstances|glue:CreateDevEndpoint|cloudformation:CreateStack|datapipeline:CreatePipeline)"'],
      "$SINK grants an action that can leak credentials or data, or let the holder raise their own privileges; check it is scoped to specific resources.",
      "Scope the action to specific resource ARNs and add conditions.",
      '      "Action": "iam:PassRole",',
      '      "Action": "s3:ListBucket",', conf="low",
      semgrep=[r"::no-iam-(creds-exposure|data-exfiltration|priv-esc-funcs|priv-esc-other-users|priv-esc-roles|resource-exposure)$"])

check("tf.aws.encryption-at-rest", "A search domain, Kinesis stream or SQS queue is not encrypted", "medium", [311],
      ["aws_elasticsearch_domain", "aws_opensearch_domain", "aws_kinesis_stream", "aws_sqs_queue"],
      "$SINK stores or passes data without encryption at rest.",
      "Turn on encrypt_at_rest, encryption_type = \"KMS\", or SQS server-side encryption.",
      missing=['encrypt_at_rest\\s*\\{[^}]*enabled\\s*=\\s*true', 'encryption_type\\s*=\\s*"KMS"', 'kms_master_key_id\\s*=', 'sqs_managed_sse_enabled\\s*=\\s*true'],
      good_line='encrypt_at_rest { enabled = true }', sample_type="aws_elasticsearch_domain",
      semgrep=[r"::aws-elastic-search-encryption-at-rest$", r"::aws-kinesis-stream-unencrypted$", r"::aws-sqs-queue-unencrypted$"])

check("tf.aws.search-node-encryption", "Search cluster nodes talk to each other unencrypted", "medium", [319],
      ["aws_elasticsearch_domain", "aws_opensearch_domain"], "$SINK sends data between nodes in clear text.",
      "Add node_to_node_encryption { enabled = true }.", missing='node_to_node_encryption\\s*\\{[^}]*enabled\\s*=\\s*true',
      good_line='node_to_node_encryption { enabled = true }', semgrep=[r"::aws-elasticsearch-nodetonode-encryption-not-enabled$"])

check("tf.aws.lb-access-logs", "A load balancer does not keep access logs", "low", [778],
      ["aws_lb", "aws_alb", "aws_elb"], "$SINK keeps no access logs, so requests cannot be investigated.",
      "Add access_logs { bucket = ... enabled = true }.", missing="access_logs\\s*\\{", good_line='access_logs { bucket = "logs" enabled = true }',
      semgrep=[r"::aws-elb-access-logs-not-enabled$"])

check("tf.aws.redshift-ssl", "Redshift does not require SSL", "medium", [319],
      ["aws_redshift_parameter_group"], "$SINK lets clients connect without TLS.",
      "Add a require_ssl parameter with value true.", missing='"require_ssl"\\s*\\n?\\s*value\\s*=\\s*"true"',
      good_line='parameter {\n    name  = "require_ssl"\n    value = "true"\n  }', semgrep=[r"::aws-insecure-redshift-ssl-configuration$"])

check("tf.aws.kms-rotation", "A KMS key is not rotated", "low", [320],
      ["aws_kms_key"], "$SINK keeps the same key material forever.", "Set enable_key_rotation = true.",
      missing="enable_key_rotation\\s*=\\s*true", good_line="enable_key_rotation = true", semgrep=[r"::aws-kms-no-rotation$"])

plain("tf.aws.lambda-env-credentials", "AWS keys are set in a Lambda environment", "high", [798],
      ['AWS_(ACCESS_KEY_ID|SECRET_ACCESS_KEY|SESSION_TOKEN)\\s*=\\s*"'],
      "$SINK stores AWS credentials in plain environment variables.", "Give the function an execution role instead.",
      'variables = { AWS_ACCESS_KEY_ID = "placeholder-value" }', 'variables = { LOG_LEVEL = "info" }',
      semgrep=[r"::aws-lambda-environment-credentials$"])

check("tf.aws.lambda-settings", "A Lambda function lacks tracing or environment encryption", "low", [311, 778],
      ["aws_lambda_function"], "$SINK has no X-Ray tracing or no customer-managed key for its environment variables.",
      "Add tracing_config { mode = \"Active\" } and kms_key_arn.",
      missing='tracing_config\\s*\\{[^}]*mode\\s*=\\s*"Active"[\\s\\S]*kms_key_arn|kms_key_arn[\\s\\S]*tracing_config\\s*\\{[^}]*mode\\s*=\\s*"Active"',
      good_line='kms_key_arn = aws_kms_key.main.arn\n  tracing_config { mode = "Active" }', conf="low",
      semgrep=[r"::aws-lambda-(x-ray-tracing-not-active|environment-unencrypted)$"])

check("tf.aws.lambda-permission-source", "A Lambda permission has no source ARN", "medium", [284],
      ["aws_lambda_permission"], "$SINK lets any resource of that service, in any account, call the function.",
      "Set source_arn (and source_account).", missing="source_arn\\s*=", good_line="source_arn = aws_s3_bucket.in.arn",
      semgrep=[r"::aws-lambda-permission-unrestricted-source-arn$"])

check("tf.aws.provider-static-credentials", "AWS keys are written in the provider block", "high", [798],
      ['provider\\s+"aws"'], "$SINK holds access keys in the code.", "Use environment variables, a profile or an assumed role.",
      bad='(access_key|secret_key)\\s*=\\s*"[^"$]', bad_line='access_key = "placeholder"', good_line='profile = "deploy"',
      sample_type="aws", kind="provider", conf="high", semgrep=[r"::aws-provider-static-credentials$"])

plain("tf.provisioner-exec", "A provisioner runs commands", "low", [78, 1104],
      ['provisioner\\s+"(local-exec|remote-exec)"'],
      "$SINK runs shell commands outside Terraform's plan, which reviewers often miss.",
      "Prefer provider resources or a configuration tool, and review the commands.",
      'provisioner "local-exec" { command = "echo hi" }', 'provisioner "file" { source = "a" destination = "b" }',
      semgrep=[r"::aws-provisioner-exec$"])

check("tf.aws.db-backups", "Database backups are turned off", "medium", [693],
      ["aws_db_instance", "aws_rds_cluster"], "$SINK keeps no automated backups.", "Set backup_retention_period to 7 or more.",
      bad="backup_retention_period\\s*=\\s*0\\b", bad_line="backup_retention_period = 0", good_line="backup_retention_period = 7",
      conf="high", semgrep=[r"::aws-rds-backup-no-retention$"])

check("tf.aws.db-password-in-code", "A database password is written in the code", "high", [798, 522],
      ["aws_db_instance", "aws_rds_cluster", "aws_docdb_cluster", "aws_redshift_cluster"],
      "$SINK stores the master password in the repository and in Terraform state.",
      "Use manage_master_user_password = true or read the password from a secret store.",
      bad='(?m)^\\s*(password|master_password)\\s*=\\s*"[^"$]', bad_line='password = "placeholder-pw"',
      good_line="manage_master_user_password = true", conf="high",
      semgrep=[r"::rds-insecure-password-storage-in-source-code$"])

check("tf.aws.db-public", "A database is publicly accessible", "high", [284],
      ["aws_db_instance", "aws_rds_cluster_instance"], "$SINK can be reached from the internet.",
      "Set publicly_accessible = false.", bad="publicly_accessible\\s*=\\s*true", bad_line="publicly_accessible = true",
      good_line="publicly_accessible = false", conf="high", semgrep=[r"::rds-public-access$"])

plain("tf.aws.ssm-document-logging", "An SSM document turns off log encryption", "low", [311],
      ['(s3EncryptionEnabled|cloudWatchEncryptionEnabled)\\\\?"?\\s*[:=]\\s*false'],
      "$SINK writes session logs without encryption.", "Set s3EncryptionEnabled and cloudWatchEncryptionEnabled to true.",
      'content = jsonencode({ inputs = { s3EncryptionEnabled = false } })', 'content = jsonencode({ inputs = { s3EncryptionEnabled = true } })',
      semgrep=[r"::aws-ssm-document-logging-issues$"])

check("tf.aws.transfer-public", "A Transfer Family server has a public endpoint", "medium", [284],
      ["aws_transfer_server"], "$SINK is reachable from the internet.", "Set endpoint_type = \"VPC\".",
      missing='endpoint_type\\s*=\\s*"VPC"', good_line='endpoint_type = "VPC"', semgrep=[r"::aws-transfer-server-is-public$"])

check("tf.aws.workspaces-unencrypted", "WorkSpaces volumes are not encrypted", "medium", [311],
      ["aws_workspaces_workspace"], "$SINK stores user data on unencrypted volumes.",
      "Set root_volume_encryption_enabled and user_volume_encryption_enabled to true.",
      missing='root_volume_encryption_enabled\\s*=\\s*true[\\s\\S]*user_volume_encryption_enabled\\s*=\\s*true',
      good_line='root_volume_encryption_enabled = true\n  user_volume_encryption_enabled = true',
      semgrep=[r"::aws-workspaces-(root|user)-volume-unencrypted$"])

plain("tf.aws.github-oidc-any-repo", "A GitHub OIDC trust policy accepts any repository", "high", [284, 863],
      ['token\\.actions\\.githubusercontent\\.com:sub[^\\n]*"(repo:)?\\*"', '"repo:\\*'],
      "$SINK lets workflows from any GitHub repository assume the role.",
      "Restrict the sub claim to your repository and branch, such as repo:org/app:ref:refs/heads/main.",
      'values = ["repo:*"]\n  variable = "token.actions.githubusercontent.com:sub"',
      'values = ["repo:acme/app:ref:refs/heads/main"]', semgrep=[r"::unrestricted-github-oidc-policy$"])

check("tf.aws.eks-control-plane", "An EKS cluster's API is public or its audit logs are off", "medium", [284, 778],
      ["aws_eks_cluster"], "$SINK exposes the Kubernetes API to the internet or keeps no audit log.",
      "Set endpoint_public_access = false and enabled_cluster_log_types to include api, audit and authenticator.",
      bad="endpoint_public_access\\s*=\\s*true", missing='enabled_cluster_log_types\\s*=\\s*\\[[^\\]]*"audit"',
      bad_line="endpoint_public_access = true", good_line='enabled_cluster_log_types = ["api", "audit", "authenticator"]',
      semgrep=[r"::aws-eks-(insufficient-control-plane-logging|public-endpoint-enabled)$"])

plain("tf.aws.s3-public", "An S3 bucket is public or allows any origin", "high", [284, 942],
      ['acl\\s*=\\s*"public-read(-write)?"', 'allowed_origins\\s*=\\s*\\["\\*"\\]', '"AccessControl"\\s*:\\s*"PublicRead(Write)?"'],
      "$SINK lets anyone read or write the bucket, or any website read it from a browser.",
      "Use private ACLs with a public access block, and list the allowed origins.",
      'acl = "public-read"', 'acl = "private"',
      semgrep=[r"::s3-public-r(ead|w)-bucket$", r"::all-origins-allowed$", r"^json/aws/.*::public-s3-bucket$"])

check("tf.aws.s3-encryption", "An S3 bucket has no default encryption", "low", [311],
      ["aws_s3_bucket"], "$SINK has no server-side encryption setting.",
      "Add aws_s3_bucket_server_side_encryption_configuration for the bucket.",
      missing="server_side_encryption_configuration", unless="aws_s3_bucket_server_side_encryption_configuration",
      good_line='server_side_encryption_configuration { rule { apply_server_side_encryption_by_default { sse_algorithm = "aws:kms" } } }',
      semgrep=[r"::s3-unencrypted-bucket$"])

check("tf.aws.ip-forwarding", "An instance forwards network traffic", "low", [284],
      ["aws_instance", "aws_network_interface"], "$SINK can route traffic for other hosts.",
      "Keep source_dest_check = true unless the instance is a NAT or router.",
      bad="source_dest_check\\s*=\\s*false", bad_line="source_dest_check = false", good_line="source_dest_check = true")

if __name__ == "__main__":
    RULES[:] = [r for r in RULES if r]
    write(os.path.join(ROOT, "rules/terraform/aws"), "aws.yaml", "# Terraform checks for AWS resources.\n")
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "aws_map.txt"), "w").write("\n".join(f"{a}\t{b}" for a, b in MAP))
    print(len(RULES), "rules,", len(MAP), "map entries")
