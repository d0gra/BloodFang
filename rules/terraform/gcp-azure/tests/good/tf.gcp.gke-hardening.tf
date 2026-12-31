resource "google_container_cluster" "example" {
  name = "example"
  private_cluster_config { enable_private_nodes = true }
}
