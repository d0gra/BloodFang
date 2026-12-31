# expect: tf.azure.custom-owner-role
resource "azurerm_role_definition" "example" {
  name = "example"
  permissions { actions = ["*"] }
}
