resource "azurerm_mssql_server" "example" {
  name = "example"
  ssl_minimal_tls_version_enforced = "TLS1_2"
}
