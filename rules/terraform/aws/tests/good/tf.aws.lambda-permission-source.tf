resource "aws_lambda_permission" "example" {
  name = "example"
  source_arn = aws_s3_bucket.in.arn
}
