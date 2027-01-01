# expect: tf.azure.app-service-hardening
resource "azurerm_app_service" "example" {
  name = "example"
  remote_debugging_enabled = true
}
