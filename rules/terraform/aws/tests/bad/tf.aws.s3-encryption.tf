# expect: tf.aws.s3-encryption
resource "aws_s3_bucket" "example" {
  name = "example"
}
