# expect: tf.azure.aks-hardening
resource "azurerm_kubernetes_cluster" "example" {
  name = "example"
  private_cluster_enabled = false
}
