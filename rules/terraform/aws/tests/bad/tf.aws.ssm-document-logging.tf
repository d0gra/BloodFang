# expect: tf.aws.ssm-document-logging
content = jsonencode({ inputs = { s3EncryptionEnabled = false } })
