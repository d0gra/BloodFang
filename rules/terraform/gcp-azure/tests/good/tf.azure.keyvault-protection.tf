resource "azurerm_key_vault" "example" {
  name = "example"
  purge_protection_enabled = true
  network_acls { default_action = "Deny" bypass = "AzureServices" }
}
