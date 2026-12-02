plugins {
    alias(libs.plugins.android.application)
    alias(libs.plugins.kotlin.compose)
}

// Release names come from the git tag (v1.2.3); the code follows docs/API.md section 3.
val homieVersionName = providers.gradleProperty("homieVersion").getOrElse("0.0.1")
val homieVersionCode =
    homieVersionName.split(".").map(String::toInt).let { (major, minor, patch) ->
        major * 10_000 + minor * 100 + patch
    }

android {
    namespace = "io.github.sharmaji1907.homie"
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
        applicationId = "io.github.sharmaji1907.homie"
        minSdk =
            libs.versions.min.sdk
                .get()
                .toInt()
        targetSdk =
            libs.versions.target.sdk
                .get()
                .toInt()
        versionCode = homieVersionCode
        versionName = homieVersionName
    }

    buildTypes {
        release {
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"))
            // Phones are arm64 only. Debug builds keep every ABI so the x86_64 emulator works.
            ndk { abiFilters += "arm64-v8a" }
        }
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
    implementation(project(":core"))
    implementation(project(":data"))
    implementation(project(":voice"))
    implementation(project(":ai"))

    implementation(libs.androidx.core.ktx)
    implementation(libs.androidx.activity.compose)
    implementation(platform(libs.compose.bom))
    implementation(libs.compose.ui)
    implementation(libs.compose.material3)
    implementation(libs.compose.ui.tooling.preview)
    debugImplementation(libs.compose.ui.tooling)

    testImplementation(libs.junit)
}
