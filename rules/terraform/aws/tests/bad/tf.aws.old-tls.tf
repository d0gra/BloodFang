# expect: tf.aws.old-tls
resource "aws_cloudfront_distribution" "example" {
  name = "example"
  minimum_protocol_version = "TLSv1"
}
