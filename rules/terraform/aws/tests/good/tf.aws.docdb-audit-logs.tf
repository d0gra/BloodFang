resource "aws_docdb_cluster_parameter_group" "example" {
  name = "example"
  parameter { name = "audit_logs" value = "enabled" }
}
