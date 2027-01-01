resource "google_compute_subnetwork" "example" {
  name = "example"
  private_ip_google_access = true
  log_config { aggregation_interval = "INTERVAL_5_SEC" }
}
