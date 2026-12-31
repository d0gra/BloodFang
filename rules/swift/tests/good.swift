func load(db: OpaquePointer?, name: String) {
    var stmt: OpaquePointer?
    sqlite3_prepare_v2(db, "DELETE FROM users WHERE name = ?", -1, &stmt, nil)
    var bytes = [UInt8](repeating: 0, count: 32)
    _ = SecRandomCopyBytes(kSecRandomDefault, bytes.count, &bytes)
    UserDefaults.standard.set(true, forKey: "seenOnboarding")
    let prefs = WKPreferences()
    prefs.javaScriptCanOpenWindowsAutomatically = false
}
