resource "azurerm_redis_cache" "example" {
  name = "example"
  enable_non_ssl_port = false
}
