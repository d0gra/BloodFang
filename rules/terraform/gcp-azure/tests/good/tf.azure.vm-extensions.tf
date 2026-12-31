resource "azurerm_linux_virtual_machine" "example" {
  name = "example"
  allow_extension_operations = false
}
