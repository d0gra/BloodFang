# expect: tf.aws.storage-unencrypted
resource "aws_ebs_volume" "example" {
  name = "example"
}
