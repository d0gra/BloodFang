resource "aws_backup_vault" "example" {
  name = "example"
  kms_key_id = aws_kms_key.main.arn
}
