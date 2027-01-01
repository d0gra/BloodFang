# expect: tf.azure.keyvault-items
resource "azurerm_key_vault_key" "example" {
  name = "example"
  key_type = "RSA"
}
