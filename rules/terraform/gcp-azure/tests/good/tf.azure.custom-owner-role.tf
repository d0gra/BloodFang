resource "azurerm_role_definition" "example" {
  name = "example"
  permissions { actions = ["Microsoft.Storage/*/read"] }
}
