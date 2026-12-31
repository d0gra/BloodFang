resource "azurerm_cosmosdb_account" "example" {
  name = "example"
  access_key_metadata_writes_enabled = false
}
