# expect: tf.aws.search-node-encryption
resource "aws_elasticsearch_domain" "example" {
  name = "example"
}
