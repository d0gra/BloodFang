resource "aws_kms_key" "example" {
  name = "example"
  enable_key_rotation = true
}
