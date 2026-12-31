resource "azurerm_kubernetes_cluster" "example" {
  name = "example"
  private_cluster_enabled = true
}
