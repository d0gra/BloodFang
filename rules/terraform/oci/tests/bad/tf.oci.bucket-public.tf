resource "oci_objectstorage_bucket" "files" {
  compartment_id = var.compartment
  name           = "files"
  namespace      = var.ns
  # expect: tf.oci.bucket-public
  access_type    = "ObjectRead"
  kms_key_id     = var.key
  versioning     = "Enabled"
}
