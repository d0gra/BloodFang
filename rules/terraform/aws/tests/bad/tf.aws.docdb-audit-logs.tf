# expect: tf.aws.docdb-audit-logs
resource "aws_docdb_cluster_parameter_group" "example" {
  name = "example"
}
