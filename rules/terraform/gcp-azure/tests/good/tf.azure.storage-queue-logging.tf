resource "azurerm_storage_account" "example" {
  name = "example"
  queue_properties { logging { read = true write = true delete = true version = "1.0" } }
}
