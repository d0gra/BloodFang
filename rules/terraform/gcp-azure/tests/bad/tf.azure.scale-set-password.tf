# expect: tf.azure.scale-set-password
resource "azurerm_linux_virtual_machine_scale_set" "example" {
  name = "example"
  disable_password_authentication = false
}
