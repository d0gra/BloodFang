resource "aws_launch_configuration" "example" {
  name = "example"
  root_block_device { encrypted = true }
}
