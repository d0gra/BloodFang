# expect: tf.azure.automation-unencrypted
resource "azurerm_automation_variable_datetime" "example" {
  name = "example"
}
