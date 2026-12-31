import sys
import os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
from common import check, plain, write, RULES, MAP

G = r"^terraform/gcp/.*::gcp-"
A = r"^terraform/azure/.*::azure-"

# ---------------- GCP ----------------
check("tf.gcp.cmk-missing", "A Google Cloud resource is not encrypted with a customer-managed key", "low", [311, 320],
      ["google_artifact_registry_repository", "google_bigquery_dataset", "google_bigquery_table", "google_bigtable_instance",
       "google_compute_disk", "google_compute_instance", "google_dataflow_job", "google_dataproc_cluster",
       "google_pubsub_topic", "google_spanner_database", "google_vertex_ai_dataset", "google_vertex_ai_metadata_store"],
      "$SINK uses Google-managed encryption keys, so you cannot control, audit or revoke the key.",
      "Set the resource's KMS key (kms_key_name, kms_key_self_link or encryption_spec).",
      missing=["kms_key_(name|self_link)\\s*=", "\\bkms_key\\s*=", "default_kms_key_name\\s*=", "encryption_spec\\s*\\{", "encryption_config\\s*\\{", "disk_encryption_key\\s*\\{", "\\bkey_name\\s*="],
      good_line="kms_key_name = google_kms_crypto_key.main.id", conf="low",
      semgrep=[G + r"(artifact-registry|bigquery-dataset|bigquery-table|bigtable-instance|dataflow-job|dataproc-cluster|pubsub|spanner-database|vertexai-dataset|vertexai-metadata-store)-encrypted-with-cmk$",
               G + r"compute-(boot-)?disk-encryption$"])

check("tf.gcp.public-iam-member", "A Google Cloud resource is shared with allUsers or allAuthenticatedUsers", "high", [284],
      ["google_artifact_registry_repository_iam_binding", "google_artifact_registry_repository_iam_member",
       "google_bigquery_table_iam_binding", "google_bigquery_table_iam_member", "google_dataproc_cluster_iam_binding",
       "google_dataproc_cluster_iam_member", "google_pubsub_topic_iam_binding", "google_pubsub_topic_iam_member",
       "google_cloud_run_service_iam_binding", "google_cloud_run_service_iam_member", "google_storage_bucket_iam_binding",
       "google_storage_bucket_iam_member"],
      "$SINK grants access to everyone on the internet or every Google account.", "Grant the role to specific users, groups or service accounts.",
      bad='"(allUsers|allAuthenticatedUsers)"', bad_line='member = "allUsers"', good_line='member = "group:team@example.com"', conf="high",
      semgrep=[G + r"(artifact-registry-private-repo|bigquery-private-table|dataproc-private-cluster|pubsub-private-topic|run-private-service|storage-bucket-not-public)-iam-(binding|member)$"])

check("tf.gcp.private-network-missing", "A Google Cloud service runs with public IP addresses", "medium", [284],
      ["google_cloudbuild_worker_pool", "google_dataflow_job", "google_data_fusion_instance", "google_notebooks_instance"],
      "$SINK gives its workers or instance public IP addresses.", "Turn off external IPs (no_external_ip_address, ip_configuration = \"WORKER_IP_PRIVATE\", private_instance = true, no_public_ip = true).",
      missing=['no_external_ip(_address)?\\s*=\\s*true', 'ip_configuration\\s*=\\s*"WORKER_IP_PRIVATE"', 'private_instance\\s*=\\s*true', 'no_public_ip\\s*=\\s*true'],
      good_line="private_instance = true", sample_type="google_data_fusion_instance",
      semgrep=[G + r"(build-workers-private|dataflow-private-job|datafusion-private-instance|vertexai-private-instance)$"])

check("tf.gcp.bucket-settings", "A storage bucket lacks access logs or uniform access", "low", [778, 284],
      ["google_storage_bucket"], "$SINK keeps no access logs, or allows per-object ACLs that are easy to make public.",
      "Add a logging block and set uniform_bucket_level_access = true.",
      missing='uniform_bucket_level_access\\s*=\\s*true[\\s\\S]*logging\\s*\\{|logging\\s*\\{[\\s\\S]*uniform_bucket_level_access\\s*=\\s*true',
      good_line='uniform_bucket_level_access = true\n  logging { log_bucket = "logs" }',
      semgrep=[G + r"(cloud-storage-logging|storage-bucket-uniform-access)$"])

check("tf.gcp.firewall-open", "A firewall rule allows a sensitive port from the internet", "high", [284],
      ["google_compute_firewall"], "$SINK allows traffic from 0.0.0.0/0, which exposes the ports it opens to everyone.",
      "Limit source_ranges to the networks that need access.",
      bad='source_ranges\\s*=\\s*\\[[^\\]]*"([0-9.]+/0|::/0)"', bad_line='source_ranges = ["0.0.0.0/0"]', good_line='source_ranges = ["10.0.0.0/8"]',
      semgrep=[G + r"compute-firewall-unrestricted-ingress-\d+$"])

check("tf.gcp.instance-settings", "A VM forwards traffic, has a public IP, opens serial ports or skips OS Login", "medium", [284, 269],
      ["google_compute_instance", "google_compute_instance_template", "google_dataproc_cluster"],
      "$SINK can route others' traffic, is reachable from the internet, or allows serial-port or key-based logins outside OS Login.",
      "Remove can_ip_forward and access_config, and set serial-port-enable = false and enable-oslogin = true in metadata.",
      bad=['can_ip_forward\\s*=\\s*true', 'access_config\\s*\\{', '"?serial-port-enable"?\\s*=\\s*"?(true|TRUE|1)"?', '"?enable-oslogin"?\\s*=\\s*"?(false|FALSE|0)"?', 'internal_ip_only\\s*=\\s*false'],
      bad_line="can_ip_forward = true", good_line="can_ip_forward = false", conf="high",
      semgrep=[G + r"compute-(ip-forward|public-ip|serial-ports|os-login|template-ip-forward|template-public-ip)$", G + r"dataproc-cluster-public-ip$"])

check("tf.gcp.project-oslogin", "Project metadata turns OS Login off", "medium", [269],
      ["google_compute_project_metadata"], "$SINK lets VMs use SSH keys in metadata instead of IAM-controlled OS Login.",
      "Set enable-oslogin = \"TRUE\".", missing='"?enable-oslogin"?\\s*=\\s*"?(true|TRUE)"?', good_line='metadata = { enable-oslogin = "TRUE" }',
      semgrep=[G + r"compute-project-os-login$"])

check("tf.gcp.ssl-policy", "A load balancer SSL policy allows old TLS", "high", [326],
      ["google_compute_ssl_policy"], "$SINK accepts TLS 1.0 or 1.1, or uses a profile with weak ciphers.",
      "Set min_tls_version = \"TLS_1_2\" and profile = \"MODERN\" or \"RESTRICTED\".",
      bad=['min_tls_version\\s*=\\s*"TLS_1_[01]"', 'profile\\s*=\\s*"COMPATIBLE"'], missing='min_tls_version\\s*=\\s*"TLS_1_[23]"',
      bad_line='min_tls_version = "TLS_1_0"', good_line='min_tls_version = "TLS_1_2"', conf="high",
      semgrep=[G + r"compute-ssl-policy$", G + r"insecure-load-balancer-tls-version$"])

check("tf.gcp.datafusion-observability", "Data Fusion logging or monitoring is off", "low", [778],
      ["google_data_fusion_instance"], "$SINK does not send logs or metrics to Cloud Logging and Monitoring.",
      "Set enable_stackdriver_logging and enable_stackdriver_monitoring to true.",
      missing='enable_stackdriver_logging\\s*=\\s*true[\\s\\S]*enable_stackdriver_monitoring\\s*=\\s*true|enable_stackdriver_monitoring\\s*=\\s*true[\\s\\S]*enable_stackdriver_logging\\s*=\\s*true',
      good_line="enable_stackdriver_logging = true\n  enable_stackdriver_monitoring = true",
      semgrep=[G + r"datafusion-stack-driver-(logging|monitoring)$"])

check("tf.gcp.dnssec-rsasha1", "DNSSEC signs with RSASHA1", "medium", [327],
      ["google_dns_managed_zone"], "$SINK uses the SHA-1 based RSASHA1 algorithm.", "Use RSASHA256 or ECDSAP256SHA256.",
      bad='algorithm\\s*=\\s*"rsasha1"', bad_line='algorithm = "rsasha1"', good_line='algorithm = "rsasha256"', conf="high",
      semgrep=[G + r"dns-key-specs-rsasha1$"])

check("tf.gcp.iam-dangerous-roles", "A broad IAM grant gives impersonation, service-account use or default-service-account access", "high", [269, 250],
      ["google_folder_iam_binding", "google_folder_iam_member", "google_organization_iam_binding", "google_organization_iam_member",
       "google_project_iam_binding", "google_project_iam_member"],
      "$SINK lets members act as any service account, or gives a default service account broad access.",
      "Grant serviceAccountUser or TokenCreator on single service accounts, and use dedicated service accounts.",
      bad=['role\\s*=\\s*"roles/iam\\.(serviceAccountUser|serviceAccountTokenCreator)"', '-compute@developer\\.gserviceaccount\\.com', '@appspot\\.gserviceaccount\\.com'],
      bad_line='role = "roles/iam.serviceAccountUser"', good_line='role = "roles/viewer"', conf="high",
      semgrep=[G + r"(folder|org|project)-(impersonation-roles|member-default-service-account)-iam-(binding|member)$", G + r"project-service-account-user-iam-(binding|member)$"])

check("tf.gcp.gke-hardening", "A GKE cluster uses legacy or weak settings", "medium", [284, 287, 778],
      ["google_container_cluster"], "$SINK keeps basic auth, client certificates, legacy ABAC, legacy metadata, public endpoints or turns off logging, monitoring or network policy.",
      "Remove master_auth credentials, set enable_legacy_abac = false, keep logging and monitoring, add private_cluster_config and master_authorized_networks_config.",
      bad=['master_auth\\s*\\{[^}]*(username|password)\\s*=\\s*"[^"]+"', 'issue_client_certificate\\s*=\\s*true', 'enable_legacy_abac\\s*=\\s*true',
           '"?disable-legacy-endpoints"?\\s*=\\s*"?(false|FALSE)"?', 'logging_service\\s*=\\s*"none"', 'monitoring_service\\s*=\\s*"none"',
           'enable_private_endpoint\\s*=\\s*false', 'enable_integrity_monitoring\\s*=\\s*false'],
      missing=['private_cluster_config\\s*\\{'],
      bad_line="enable_legacy_abac = true", good_line='private_cluster_config { enable_private_nodes = true }', conf="medium",
      semgrep=[G + r"gke-(basic-auth|client-certificate-disabled|cluster-logging|legacy-auth-enabled|legacy-instance-metadata-disabled|monitoring-enabled|private-cluster-config|public-control-plane|ensure-integrity-monitoring)$"])

check("tf.gcp.gke-missing-controls", "A GKE cluster lacks authorized networks, network policy, flow logs, Google Groups RBAC or pod security", "low", [284],
      ["google_container_cluster"], "$SINK is missing a control that limits who and what can reach the cluster.",
      "Add master_authorized_networks_config, network_policy, authenticator_groups_config and VPC flow logs on the subnet.",
      missing='master_authorized_networks_config\\s*\\{', good_line='master_authorized_networks_config { cidr_blocks { cidr_block = "10.0.0.0/8" } }',
      conf="low",
      semgrep=[G + r"gke-(master-authz-networks-enabled|network-policy-enabled|enabled-vpc-flow-logs|kubernetes-rbac-google-groups|pod-security-policy-enabled)$"])

check("tf.gcp.gke-nodepool-integrity", "A GKE node pool turns integrity monitoring off", "low", [693],
      ["google_container_node_pool"], "$SINK runs nodes without boot integrity monitoring.", "Set shielded_instance_config { enable_integrity_monitoring = true }.",
      bad='enable_integrity_monitoring\\s*=\\s*false', bad_line="enable_integrity_monitoring = false", good_line="enable_integrity_monitoring = true",
      semgrep=[G + r"gke-nodepool-integrity-monitoring$"])

check("tf.gcp.kms-prevent-destroy", "A KMS key can be destroyed by Terraform", "low", [693],
      ["google_kms_crypto_key"], "$SINK has no lifecycle prevent_destroy, so a mistaken destroy loses all data encrypted with it.",
      "Add lifecycle { prevent_destroy = true }.", missing='prevent_destroy\\s*=\\s*true', good_line="lifecycle { prevent_destroy = true }",
      semgrep=[G + r"kms-prevent-destroy$"])

check("tf.gcp.redis-security", "Memorystore Redis has no AUTH or in-transit encryption", "medium", [287, 319],
      ["google_redis_instance"], "$SINK lets any client on the network connect, or sends data unencrypted.",
      "Set auth_enabled = true and transit_encryption_mode = \"SERVER_AUTHENTICATION\".",
      missing='auth_enabled\\s*=\\s*true[\\s\\S]*SERVER_AUTHENTICATION|SERVER_AUTHENTICATION[\\s\\S]*auth_enabled\\s*=\\s*true',
      good_line='auth_enabled = true\n  transit_encryption_mode = "SERVER_AUTHENTICATION"',
      semgrep=[G + r"memory-store-for-redis-(auth-enabled|intransit-encryption)$"])

check("tf.gcp.default-network", "A project keeps the default network", "low", [284],
      ["google_project"], "$SINK creates the default network, whose firewall rules allow broad access.", "Set auto_create_network = false.",
      missing='auto_create_network\\s*=\\s*false', good_line="auto_create_network = false", semgrep=[G + r"project-default-network$"])

check("tf.gcp.cloudsql-exposure", "Cloud SQL accepts unencrypted or public connections", "high", [319, 284],
      ["google_sql_database_instance"], "$SINK allows connections without TLS, or from any address.",
      "Set ssl_mode = \"ENCRYPTED_ONLY\" (or require_ssl = true), and remove 0.0.0.0/0 from authorized_networks.",
      bad=['value\\s*=\\s*"0\\.0\\.0\\.0/0"', 'require_ssl\\s*=\\s*false', 'ssl_mode\\s*=\\s*"ALLOW_UNENCRYPTED_AND_ENCRYPTED"', 'ipv4_enabled\\s*=\\s*true'],
      missing=['require_ssl\\s*=\\s*true', 'ssl_mode\\s*=\\s*"(ENCRYPTED_ONLY|TRUSTED_CLIENT_CERTIFICATE_REQUIRED)"'],
      bad_line='require_ssl = false', good_line='ssl_mode = "ENCRYPTED_ONLY"',
      semgrep=[G + r"sql-(database-require-ssl|database-ssl-insecure-value-postgres-mysql|database-ssl-insecure-value-sqlserver|public-database)$", G + r"sqlserver-no-public-ip$"])

check("tf.gcp.subnet-settings", "A subnet lacks flow logs or private Google access", "low", [778],
      ["google_compute_subnetwork"], "$SINK keeps no VPC flow logs, or sends Google API traffic over public IPs.",
      "Add log_config and set private_ip_google_access = true.",
      missing='log_config\\s*\\{[\\s\\S]*private_ip_google_access\\s*=\\s*true|private_ip_google_access\\s*=\\s*true[\\s\\S]*log_config\\s*\\{',
      good_line='private_ip_google_access = true\n  log_config { aggregation_interval = "INTERVAL_5_SEC" }',
      semgrep=[G + r"sub-network-(logging-enabled|private-google-enabled)$"])

# ---------------- Azure ----------------
check("tf.azure.ip-forwarding", "A network interface forwards traffic", "low", [284],
      ["azurerm_network_interface"], "$SINK can route traffic for other hosts.", "Remove enable_ip_forwarding unless the VM is a router.",
      bad='(enable_)?ip_forwarding(_enabled)?\\s*=\\s*true', bad_line="enable_ip_forwarding = true", good_line="enable_ip_forwarding = false",
      semgrep=[A + r"networkinterface-enable-ip-forwarding$"])

check("tf.azure.aks-hardening", "An AKS cluster is public, unrestricted or has no disk encryption set", "medium", [284, 311],
      ["azurerm_kubernetes_cluster"], "$SINK exposes the API server to any address, is not private, or encrypts disks with platform keys.",
      "Set private_cluster_enabled = true or api_server_authorized_ip_ranges, and disk_encryption_set_id.",
      missing=['private_cluster_enabled\\s*=\\s*true', 'authorized_ip_ranges\\s*='], bad='private_cluster_enabled\\s*=\\s*false',
      bad_line="private_cluster_enabled = false", good_line="private_cluster_enabled = true",
      semgrep=[A + r"aks-(apiserver-auth-ip-ranges|private-clusters-enabled)$"])

check("tf.azure.cmk-missing", "An Azure resource is not encrypted with a customer-managed key", "low", [311, 320],
      ["azurerm_kubernetes_cluster", "azurerm_batch_account", "azurerm_cosmosdb_account", "azurerm_managed_disk",
       "azurerm_linux_virtual_machine_scale_set", "azurerm_windows_virtual_machine_scale_set"],
      "$SINK uses platform-managed keys, so you cannot control, audit or revoke the key.",
      "Set the resource's key setting (disk_encryption_set_id, key_vault_key_id, key_vault_reference or encryption_at_host_enabled).",
      missing=['disk_encryption_set_id\\s*=', 'key_vault_key_id\\s*=', 'key_vault_reference\\s*\\{', 'encryption_at_host_enabled\\s*=\\s*true', 'encryption_settings\\s*\\{'],
      good_line="disk_encryption_set_id = azurerm_disk_encryption_set.main.id", conf="low", sample_type="azurerm_managed_disk",
      semgrep=[A + r"(aks-uses-disk-encryptionset|batchaccount-uses-keyvault-encrpytion|cosmosdb-have-cmk|managed-disk-encryption-set|managed-disk-encryption|vmencryption-at-host-enabled)$"])

check("tf.azure.private-network", "An Azure service is reachable from the public internet", "medium", [284],
      ["azurerm_api_management", "azurerm_cognitive_account", "azurerm_container_group", "azurerm_cosmosdb_account",
       "azurerm_data_factory", "azurerm_eventgrid_domain", "azurerm_iothub", "azurerm_mariadb_server", "azurerm_mysql_server",
       "azurerm_postgresql_server", "azurerm_redis_cache", "azurerm_search_service", "azurerm_mssql_server", "azurerm_storage_sync",
       "azurerm_synapse_workspace"],
      "$SINK accepts connections from public networks.", "Set public_network_access_enabled = false and use private endpoints or a virtual network.",
      bad=['public_network_access(_enabled)?\\s*=\\s*(true|"Enabled")', 'incoming_traffic_policy\\s*=\\s*"AllowAllTraffic"', 'is_virtual_network_filter_enabled\\s*=\\s*false', 'ip_address_type\\s*=\\s*"Public"'],
      bad_line="public_network_access_enabled = true", good_line="public_network_access_enabled = false", conf="medium",
      semgrep=[A + r"(apiservices-use-virtualnetwork|cognitiveservices-disables-public-network|containergroup-deployed-into-virtualnetwork|cosmosdb-accounts-restricted-access|cosmosdb-disables-public-network|datafactory-no-public-network-access|eventgrid-domain-network-access|iot-no-public-network-access|mariadb-public-access-disabled|mysql-public-access-disabled|postgresql-server-public-access-disabled|redis-cache-public-network-access-enabled|search-publicnetwork-access-disabled|sqlserver-public-access-disabled|storage-sync-public-access-disabled)$"])

check("tf.azure.app-service-hardening", "An App Service or Function App weakens transport, auth or diagnostics", "medium", [319, 287, 778, 489],
      ["azurerm_app_service", "azurerm_function_app", "azurerm_linux_web_app", "azurerm_windows_web_app", "azurerm_linux_function_app", "azurerm_windows_function_app"],
      "$SINK allows HTTP, old TLS, no client certificates or authentication, remote debugging, wildcard CORS, or turns off logs.",
      "Set https_only = true, min_tls_version = \"1.2\", http2_enabled = true, client_cert_enabled = true, an identity and auth_settings, and keep logs on.",
      bad=['https_only\\s*=\\s*false', 'min_tls_version\\s*=\\s*"1\\.[01]"', 'remote_debugging_enabled\\s*=\\s*true', 'allowed_origins\\s*=\\s*\\[[^\\]]*"\\*"',
           'detailed_error_messages(_enabled)?\\s*=\\s*false', 'failed_request_tracing(_enabled)?\\s*=\\s*false', 'http2_enabled\\s*=\\s*false', 'client_cert_enabled\\s*=\\s*false'],
      missing=['https_only\\s*=\\s*true'],
      bad_line="remote_debugging_enabled = true", good_line="https_only = true", conf="medium", sample_type="azurerm_app_service",
      semgrep=[A + r"appservice-.*$", A + r"functionapp-.*$", A + r"functionapps-enable-auth$", A + r"remote-debugging-not-enabled$"])

check("tf.azure.automation-unencrypted", "An Automation variable is not encrypted", "medium", [311],
      ["azurerm_automation_variable_datetime", "azurerm_automation_variable_int", "azurerm_automation_variable_string", "azurerm_automation_variable_bool"],
      "$SINK stores its value unencrypted.", "Set encrypted = true.", missing='encrypted\\s*=\\s*true', good_line="encrypted = true",
      semgrep=[A + r"automation-encrypted$"])

check("tf.azure.cosmosdb-key-writes", "Cosmos DB lets account keys change metadata", "low", [284],
      ["azurerm_cosmosdb_account"], "$SINK lets anyone with an account key change databases and containers.",
      "Set access_key_metadata_writes_enabled = false.", missing='access_key_metadata_writes_enabled\\s*=\\s*false',
      good_line="access_key_metadata_writes_enabled = false", semgrep=[A + r"cosmosdb-disable-access-key-write$"])

check("tf.azure.custom-owner-role", "A custom role grants every action at subscription scope", "high", [269],
      ["azurerm_role_definition"], "$SINK recreates the Owner role with actions = [\"*\"].", "List only the actions the role needs.",
      bad='actions\\s*=\\s*\\[\\s*"\\*"\\s*\\]', bad_line='permissions { actions = ["*"] }', good_line='permissions { actions = ["Microsoft.Storage/*/read"] }',
      conf="high", semgrep=[A + r"customrole-definition-subscription-owner$"])

check("tf.azure.data-encryption", "Data services skip extra encryption", "low", [311],
      ["azurerm_kusto_cluster", "azurerm_data_lake_store", "azurerm_mysql_server", "azurerm_postgresql_server"],
      "$SINK does not turn on disk, double or infrastructure encryption.",
      "Set enable_disk_encryption, double_encryption_enabled, encryption_state = \"Enabled\" or infrastructure_encryption_enabled = true.",
      missing=['enable_disk_encryption\\s*=\\s*true', 'disk_encryption_enabled\\s*=\\s*true', 'double_encryption_enabled\\s*=\\s*true', 'encryption_state\\s*=\\s*"Enabled"', 'infrastructure_encryption_enabled\\s*=\\s*true'],
      good_line="infrastructure_encryption_enabled = true", sample_type="azurerm_mysql_server",
      semgrep=[A + r"(dataexplorer-double-encryption-enabled|dataexplorer-uses-disk-encryption|datalake-store-encryption|mysql-encryption-enabled|postgresql-encryption-enabled)$"])

check("tf.azure.datafactory-git", "A Data Factory is not connected to source control", "low", [693],
      ["azurerm_data_factory"], "$SINK has no Git repository, so pipeline changes are not reviewed or tracked.",
      "Add github_configuration or vsts_configuration.", missing='(github|vsts)_configuration\\s*\\{', good_line='github_configuration { account_name = "acme" }',
      semgrep=[A + r"datafactory-uses-git-repository$"])

check("tf.azure.vm-extensions", "A VM allows extension operations", "low", [250],
      ["azurerm_linux_virtual_machine", "azurerm_windows_virtual_machine"],
      "$SINK lets extensions run code on the VM as root or SYSTEM.", "Set allow_extension_operations = false if the VM needs no extensions.",
      missing='allow_extension_operations\\s*=\\s*false', good_line="allow_extension_operations = false", conf="low",
      semgrep=[A + r"instance-extensions$"])

check("tf.azure.keyvault-items", "A Key Vault key or secret never expires, or a key is not in an HSM", "low", [320, 798],
      ["azurerm_key_vault_key", "azurerm_key_vault_secret"], "$SINK has no expiration_date, or is a software key.",
      "Set expiration_date, and key_type = \"RSA-HSM\" or \"EC-HSM\" for keys.", missing='expiration_date\\s*=',
      bad='key_type\\s*=\\s*"(RSA|EC)"', bad_line='key_type = "RSA"', good_line='expiration_date = "2027-12-31T00:00:00Z"',
      semgrep=[A + r"(key-backedby-hsm|key-no-expiration-date|keyvault-ensure-key-expires|keyvault-ensure-secret-expires)$"])

check("tf.azure.keyvault-protection", "A Key Vault lacks purge protection or network rules", "medium", [693, 284],
      ["azurerm_key_vault"], "$SINK can be purged right after deletion, or accepts connections from any network.",
      "Set purge_protection_enabled = true and add network_acls { default_action = \"Deny\" }.",
      missing='purge_protection_enabled\\s*=\\s*true[\\s\\S]*network_acls\\s*\\{|network_acls\\s*\\{[\\s\\S]*purge_protection_enabled\\s*=\\s*true',
      good_line='purge_protection_enabled = true\n  network_acls { default_action = "Deny" bypass = "AzureServices" }',
      semgrep=[A + r"keyvault-(purge-enabled|specify-network-acl)$"])

check("tf.azure.db-tls", "A database server allows old TLS or no SSL", "high", [326, 319],
      ["azurerm_mssql_server", "azurerm_mysql_server", "azurerm_postgresql_server", "azurerm_mariadb_server"],
      "$SINK accepts TLS 1.0 or 1.1, or connections without SSL.", "Set minimum_tls_version or ssl_minimal_tls_version_enforced to 1.2 and ssl_enforcement_enabled = true.",
      bad=['(minimum_tls_version|ssl_minimal_tls_version_enforced)\\s*=\\s*"(1\\.0|1\\.1|TLS1_0|TLS1_1|TLSEnforcementDisabled)"', 'ssl_enforcement_enabled\\s*=\\s*false'],
      bad_line='ssl_minimal_tls_version_enforced = "TLS1_0"', good_line='ssl_minimal_tls_version_enforced = "TLS1_2"', conf="high",
      semgrep=[A + r"(mssql-service-mintls-version|mysql-mintls-version|postgresql-min-tls-version)$"])

check("tf.azure.redis-non-ssl", "Azure Cache for Redis opens the non-SSL port", "medium", [319],
      ["azurerm_redis_cache"], "$SINK accepts unencrypted connections on port 6379.", "Set enable_non_ssl_port = false.",
      bad='(enable_)?non_ssl_port(_enabled)?\\s*=\\s*true', bad_line="enable_non_ssl_port = true", good_line="enable_non_ssl_port = false", conf="high",
      semgrep=[A + r"redis-cache-enable-non-ssl-port$"])

check("tf.azure.scale-set-password", "A Linux scale set allows password login", "medium", [287],
      ["azurerm_linux_virtual_machine_scale_set", "azurerm_linux_virtual_machine"], "$SINK allows SSH logins with passwords.",
      "Set disable_password_authentication = true and use SSH keys.", bad='disable_password_authentication\\s*=\\s*false',
      bad_line="disable_password_authentication = false", good_line="disable_password_authentication = true", conf="high",
      semgrep=[A + r"scale-set-password$"])

check("tf.azure.service-fabric-protection", "Service Fabric cluster traffic is not encrypted and signed", "medium", [319],
      ["azurerm_service_fabric_cluster"], "$SINK does not set ClusterProtectionLevel to EncryptAndSign.",
      "Add a Security fabric setting with ClusterProtectionLevel = \"EncryptAndSign\".", missing='"?ClusterProtectionLevel"?\\s*=\\s*"EncryptAndSign"',
      good_line='fabric_settings { name = "Security" parameters = { "ClusterProtectionLevel" = "EncryptAndSign" } }',
      semgrep=[A + r"service-fabric-cluster-protection-level$"])

check("tf.azure.sql-firewall-open", "A database firewall rule allows the whole internet", "high", [284],
      ["azurerm_mysql_firewall_rule", "azurerm_postgresql_firewall_rule", "azurerm_mariadb_firewall_rule", "azurerm_mssql_firewall_rule", "azurerm_sql_firewall_rule"],
      "$SINK allows connections from every address.", "Limit the rule to known address ranges.",
      bad=['start_ip_address\\s*=\\s*"0\\.0\\.0\\.0"[\\s\\S]*end_ip_address\\s*=\\s*"255\\.255\\.255\\.255"'],
      bad_line='start_ip_address = "0.0.0.0"\n  end_ip_address = "255.255.255.255"', good_line='start_ip_address = "10.0.0.1"\n  end_ip_address = "10.0.0.9"', conf="high",
      semgrep=[A + r"sqlserver-no-public-access$"])

check("tf.azure.storage-hardening", "A storage account allows HTTP, old TLS, public blobs or open network access", "high", [319, 326, 284],
      ["azurerm_storage_account", "azurerm_storage_account_network_rules", "azurerm_storage_container"],
      "$SINK accepts HTTP or TLS below 1.2, allows public blob access, or lets any network in.",
      "Set enable_https_traffic_only / https_traffic_only_enabled = true, min_tls_version = \"TLS1_2\", allow_nested_items_to_be_public = false, and network rules with default_action = \"Deny\".",
      bad=['(enable_https_traffic_only|https_traffic_only_enabled)\\s*=\\s*false', 'min_tls_version\\s*=\\s*"TLS1_[01]"', '(allow_blob_public_access|allow_nested_items_to_be_public)\\s*=\\s*true',
           'default_action\\s*=\\s*"Allow"', 'container_access_type\\s*=\\s*"(blob|container)"', 'bypass\\s*=\\s*\\[\\s*\\]'],
      bad_line='min_tls_version = "TLS1_0"', good_line='min_tls_version = "TLS1_2"', conf="high", sample_type="azurerm_storage_account",
      semgrep=[A + r"storage-(account-disable-public-access|account-minimum-tlsversion|blob-service-container-private-access|allow-microsoft-service-bypass|default-action-deny|enforce-https|use-secure-tls-policy)$"])

check("tf.azure.storage-queue-logging", "Storage queue logging is not configured", "low", [778],
      ["azurerm_storage_account"], "$SINK keeps no logs for queue reads, writes and deletes.",
      "Add queue_properties { logging { read = true write = true delete = true } }.", missing='queue_properties\\s*\\{[\\s\\S]*logging\\s*\\{',
      good_line='queue_properties { logging { read = true write = true delete = true version = "1.0" } }', conf="low",
      semgrep=[A + r"storage-queue-services-logging$"])

if __name__ == "__main__":
    write(os.path.join(ROOT, "rules/terraform/gcp-azure"), "gcp-azure.yaml", "# Terraform checks for Google Cloud and Azure resources.\n")
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "gcp_azure_map.txt"), "w").write("\n".join(f"{a}\t{b}" for a, b in MAP))
    print(len(RULES), "rules,", len(MAP), "map entries")
