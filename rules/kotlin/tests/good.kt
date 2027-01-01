fun connect() {
    val s = SSLSocketFactory.getDefault().createSocket("db.internal", 5432)
    env.put(Context.SECURITY_AUTHENTICATION, "simple")
}
