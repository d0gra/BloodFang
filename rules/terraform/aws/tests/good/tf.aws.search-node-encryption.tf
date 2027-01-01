resource "aws_elasticsearch_domain" "example" {
  name = "example"
  node_to_node_encryption { enabled = true }
}
