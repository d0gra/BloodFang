# expect: tf.azure.cosmosdb-key-writes
resource "azurerm_cosmosdb_account" "example" {
  name = "example"
}
