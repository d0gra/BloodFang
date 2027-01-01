resource "aws_athena_workgroup" "example" {
  name = "example"
  encryption_configuration { encryption_option = "SSE_KMS" }
}
