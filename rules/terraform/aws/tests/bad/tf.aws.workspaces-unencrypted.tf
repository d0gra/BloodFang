# expect: tf.aws.workspaces-unencrypted
resource "aws_workspaces_workspace" "example" {
  name = "example"
}
