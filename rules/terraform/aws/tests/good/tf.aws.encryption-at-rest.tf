resource "aws_elasticsearch_domain" "example" {
  name = "example"
  encrypt_at_rest { enabled = true }
}
