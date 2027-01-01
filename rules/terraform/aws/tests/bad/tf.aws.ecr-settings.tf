# expect: tf.aws.ecr-settings
resource "aws_ecr_repository" "example" {
  name = "example"
}
