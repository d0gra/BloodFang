# expect: tf.aws.codebuild-artifacts-unencrypted
resource "aws_codebuild_project" "example" {
  name = "example"
  encryption_disabled = true
}
