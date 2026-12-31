resource "azurerm_service_fabric_cluster" "example" {
  name = "example"
  fabric_settings { name = "Security" parameters = { "ClusterProtectionLevel" = "EncryptAndSign" } }
}
