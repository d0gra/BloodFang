fun connect() {
    // expect: kt.jvm.risky-constructors
    val s = Socket("db.internal", 5432)
    // expect: kt.ldap.anonymous-bind
    env.put(Context.SECURITY_AUTHENTICATION, "none")
}
