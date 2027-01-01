# expect: tf.aws.encryption-at-rest
resource "aws_elasticsearch_domain" "example" {
  name = "example"
}
