// Week-0 test app. Throw-away: nothing here ships, and the module is deleted after week 0.
// It has its own application id so the real one stays unused until v1.0.
plugins {
    alias(libs.plugins.android.application)
    alias(libs.plugins.kotlin.compose)
}

android {
    namespace = "io.github.sharmaji1907.homie.spike"
    compileSdk {
        version =
            release(libs.versions.compile.sdk.major.get().toInt()) {
                minorApiLevel = libs.versions.compile.sdk.minor.get().toInt()
            }
    }

    defaultConfig {
        applicationId = "io.github.sharmaji1907.homie.spike"
        minSdk = libs.versions.min.sdk.get().toInt()
        targetSdk = libs.versions.target.sdk.get().toInt()
        versionCode = 1
        versionName = "0.0.1-spike"
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    buildFeatures {
        compose = true
    }
}

dependencies {
    implementation(libs.androidx.core.ktx)
    implementation(libs.androidx.activity.compose)
    implementation(platform(libs.compose.bom))
    implementation(libs.compose.ui)
    implementation(libs.compose.material3)
    implementation(libs.sqlite.bundled)
}
