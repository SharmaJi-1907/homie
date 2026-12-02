plugins {
    alias(libs.plugins.android.library)
}

android {
    namespace = "io.github.sharmaji1907.homie.voice"
    compileSdk {
        version =
            release(
                libs.versions.compile.sdk.major
                    .get()
                    .toInt(),
            ) {
                minorApiLevel =
                    libs.versions.compile.sdk.minor
                        .get()
                        .toInt()
            }
    }
    defaultConfig {
        minSdk =
            libs.versions.min.sdk
                .get()
                .toInt()
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
}

dependencies {
    implementation(project(":core"))
    testImplementation(libs.junit)
}
