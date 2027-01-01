resource "azurerm_managed_disk" "example" {
  name = "example"
  disk_encryption_set_id = azurerm_disk_encryption_set.main.id
}
