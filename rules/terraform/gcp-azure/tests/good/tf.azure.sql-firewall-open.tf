resource "azurerm_mysql_firewall_rule" "example" {
  name = "example"
  start_ip_address = "10.0.0.1"
  end_ip_address = "10.0.0.9"
}
