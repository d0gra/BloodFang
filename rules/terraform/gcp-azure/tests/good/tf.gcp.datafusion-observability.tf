resource "google_data_fusion_instance" "example" {
  name = "example"
  enable_stackdriver_logging = true
  enable_stackdriver_monitoring = true
}
