# expect: tf.aws.athena-encryption
resource "aws_athena_workgroup" "example" {
  name = "example"
}
