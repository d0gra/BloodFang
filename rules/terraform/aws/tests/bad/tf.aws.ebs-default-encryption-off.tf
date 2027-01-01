# expect: tf.aws.ebs-default-encryption-off
resource "aws_ebs_encryption_by_default" "example" {
  name = "example"
  enabled = false
}
