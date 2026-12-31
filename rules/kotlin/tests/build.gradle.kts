publishing {
    repositories {
        maven {
            credentials {
                username = "deploy"
                // expect: kt.gradle.hardcoded-password
                password = System.getenv("REPO_PASS") ?: "Tr0ub4dor3x"
            }
        }
    }
}
