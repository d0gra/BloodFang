resource "aws_lambda_function" "example" {
  name = "example"
  kms_key_arn = aws_kms_key.main.arn
  tracing_config { mode = "Active" }
}
