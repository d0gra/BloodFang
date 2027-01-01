# expect: tf.oci.bucket-no-cmk
# expect: tf.oci.bucket-no-versioning
resource "oci_objectstorage_bucket" "logs" {
  compartment_id = var.compartment
  name           = "logs"
  namespace      = var.ns
  access_type    = "NoPublicAccess"
}
