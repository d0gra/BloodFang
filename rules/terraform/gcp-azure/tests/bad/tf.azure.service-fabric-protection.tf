# expect: tf.azure.service-fabric-protection
resource "azurerm_service_fabric_cluster" "example" {
  name = "example"
}
