# expect: tf.azure.sql-firewall-open
resource "azurerm_mysql_firewall_rule" "example" {
  name = "example"
  start_ip_address = "0.0.0.0"
  end_ip_address = "255.255.255.255"
}
