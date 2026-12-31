resource "aws_eks_cluster" "example" {
  name = "example"
  enabled_cluster_log_types = ["api", "audit", "authenticator"]
}
