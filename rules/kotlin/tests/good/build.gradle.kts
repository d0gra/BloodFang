publishing {
    repositories {
        maven {
            credentials {
                username = "deploy"
                password = System.getenv("REPO_PASS")
            }
        }
    }
}
