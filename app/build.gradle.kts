plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
    id("org.jetbrains.kotlin.plugin.compose")
    id("org.jetbrains.kotlin.kapt")
}

android {
    namespace = "com.phishsense.mobile"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.phishsense.mobile"
        minSdk = 26
        targetSdk = 35
        versionCode = 11
        versionName = "1.6.3-phase3-v6"
        buildConfigField("boolean", "DEFAULT_LIGHT_MODE", "false")
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    buildFeatures {
        compose = true
        buildConfig = true
    }

    buildTypes {
        create("light") {
            initWith(getByName("debug"))
            applicationIdSuffix = ".light"
            versionNameSuffix = "-light"
            buildConfigField("boolean", "DEFAULT_LIGHT_MODE", "true")
            matchingFallbacks += "debug"
        }
    }

    val backendBaseUrl = providers.gradleProperty("phishSenseBackendBaseUrl").orElse("")
    defaultConfig {
        buildConfigField("String", "PHISHSENSE_BACKEND_BASE_URL", "\"${backendBaseUrl.get()}\"")
    }
}

kotlin {
    jvmToolchain(17)
}

dependencies {
    implementation(platform("androidx.compose:compose-bom:2024.12.01"))

    implementation("androidx.activity:activity-compose:1.10.0")
    implementation("androidx.core:core-ktx:1.15.0")
    implementation("androidx.compose.material3:material3")
    implementation("androidx.compose.ui:ui")
    implementation("androidx.compose.ui:ui-tooling-preview")

    implementation("androidx.lifecycle:lifecycle-viewmodel-compose:2.8.7")
    implementation("androidx.navigation:navigation-compose:2.8.5")
    implementation("androidx.lifecycle:lifecycle-runtime-ktx:2.8.7")
    implementation("androidx.room:room-runtime:2.6.1")
    implementation("androidx.room:room-ktx:2.6.1")
    kapt("androidx.room:room-compiler:2.6.1")
    implementation("androidx.work:work-runtime-ktx:2.10.0")
    implementation("com.squareup.retrofit2:retrofit:2.11.0")
    implementation("com.squareup.retrofit2:converter-gson:2.11.0")
    implementation("com.squareup.okhttp3:logging-interceptor:4.12.0")
    implementation("com.google.zxing:core:3.5.3")
    implementation("com.microsoft.onnxruntime:onnxruntime-android:1.27.0")

    debugImplementation("androidx.compose.ui:ui-tooling")

    testImplementation("junit:junit:4.13.2")
}
