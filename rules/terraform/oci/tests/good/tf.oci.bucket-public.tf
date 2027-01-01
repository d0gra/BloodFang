resource "oci_objectstorage_bucket" "files" {
  compartment_id = var.compartment
  name           = "files"
  namespace      = var.ns
  access_type    = "NoPublicAccess"
  kms_key_id     = var.key
  versioning     = "Enabled"
}
