resource "aws_cloudfront_distribution" "example" {
  name = "example"
  minimum_protocol_version = "TLSv1.2_2021"
}
