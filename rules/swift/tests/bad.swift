func load(db: OpaquePointer?, name: String) {
    // expect: swift.sqlite.string-built
    sqlite3_exec(db, "DELETE FROM users WHERE name = '\(name)'", nil, nil, nil)
    // expect: swift.random.insecure
    let token = arc4random()
    // expect: swift.userdefaults.secret
    UserDefaults.standard.set(apiToken, forKey: "authToken")
    let prefs = WKPreferences()
    // expect: swift.webview.js-open-windows
    prefs.javaScriptCanOpenWindowsAutomatically = true
}
