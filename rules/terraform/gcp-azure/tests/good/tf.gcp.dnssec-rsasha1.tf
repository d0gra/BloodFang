resource "google_dns_managed_zone" "example" {
  name = "example"
  algorithm = "rsasha256"
}
