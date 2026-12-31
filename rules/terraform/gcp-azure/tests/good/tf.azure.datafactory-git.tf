resource "azurerm_data_factory" "example" {
  name = "example"
  github_configuration { account_name = "acme" }
}
