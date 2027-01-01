# expect: tf.gcp.dnssec-rsasha1
resource "google_dns_managed_zone" "example" {
  name = "example"
  algorithm = "rsasha1"
}
