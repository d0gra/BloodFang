# expect: tf.azure.private-network
resource "azurerm_api_management" "example" {
  name = "example"
  public_network_access_enabled = true
}
