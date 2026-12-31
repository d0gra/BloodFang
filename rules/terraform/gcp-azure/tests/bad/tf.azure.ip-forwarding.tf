# expect: tf.azure.ip-forwarding
resource "azurerm_network_interface" "example" {
  name = "example"
  enable_ip_forwarding = true
}
