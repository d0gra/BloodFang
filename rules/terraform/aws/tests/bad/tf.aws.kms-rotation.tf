# expect: tf.aws.kms-rotation
resource "aws_kms_key" "example" {
  name = "example"
}
