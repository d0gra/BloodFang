resource "azurerm_storage_account" "example" {
  name = "example"
  min_tls_version = "TLS1_2"
}
