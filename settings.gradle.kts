pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}

dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
    }
}

rootProject.name = "homie"

include(":app", ":core", ":data", ":voice", ":ai")

// Week-0 test app. Throw-away; deleted after week 0.
include(":spike")
