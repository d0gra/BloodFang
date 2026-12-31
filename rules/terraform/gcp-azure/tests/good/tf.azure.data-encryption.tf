resource "azurerm_mysql_server" "example" {
  name = "example"
  infrastructure_encryption_enabled = true
}
