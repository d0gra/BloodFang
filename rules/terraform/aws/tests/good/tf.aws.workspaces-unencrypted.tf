resource "aws_workspaces_workspace" "example" {
  name = "example"
  root_volume_encryption_enabled = true
  user_volume_encryption_enabled = true
}
