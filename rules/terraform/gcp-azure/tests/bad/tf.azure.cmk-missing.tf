# expect: tf.azure.cmk-missing
resource "azurerm_managed_disk" "example" {
  name = "example"
}
