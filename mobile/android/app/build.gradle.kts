import groovy.json.JsonSlurper
import java.security.MessageDigest
import java.nio.file.Files

plugins {
    id("com.android.application")
    // The Flutter Gradle Plugin must be applied after the Android and Kotlin Gradle plugins.
    id("dev.flutter.flutter-gradle-plugin")
}

// Mac and Windows debug signers differ. An optional sibling preserves both sandboxes.
val sibling = providers.environmentVariable("KRISHI_SIBLING").orNull == "1"
if (file("google-services.json").isFile) apply(plugin = "com.google.gms.google-services")

android {
    // Compress the native libraries in transit. Android extracts them on installation.
    packaging { jniLibs.useLegacyPackaging = true }
    // Private verified exports only. Never expose the whole artifacts directory.
    sourceSets["main"].assets.srcDir("../../../artifacts/mobile")
    namespace = "in.krishi.krishi_ai"
    compileSdk = flutter.compileSdkVersion
    ndkVersion = flutter.ndkVersion

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    defaultConfig {
        applicationId = "in.krishi.krishi_ai"
        if (sibling) applicationIdSuffix = ".field"
        manifestPlaceholders["launcherName"] = if (sibling) "Krishi AI Field" else "Krishi AI"
        // You can update the following values to match your application needs.
        // For more information, see: https://flutter.dev/to/review-gradle-config.
        minSdk = flutter.minSdkVersion
        targetSdk = flutter.targetSdkVersion
        // Uses the version code from pubspec.yaml. When using split APKs, 1000 * ABI_VERSION
        // is added automatically by Flutter. (https://developer.android.com/studio/build/configure-apk-splits#configure-APK-versions)
        // You can force using the value of versionCode by specifying the `-P force-version-code-ignoring-abi=true`
        // flag during build.
        versionCode = flutter.versionCode
        versionName = flutter.versionName
    }

    // Release signing must be configured separately with an authorized key.
}

// Guard direct IDE builds as well as builds launched through the Mac scripts.
val exports = file("../../../artifacts/mobile")
val inventory = file("../../../docs/metrics/mobile-assets.json")
val verifyExports by tasks.registering {
    inputs.dir(exports)
    inputs.file(inventory)
    doLast {
        val hashes = JsonSlurper().parse(inventory) as Map<*, *>
        val expected = listOf("rice", "maize", "soybean", "tea").flatMap {
            listOf("$it.onnx", "$it.json")
        }.toSet()
        check(hashes.keys == expected && exports.list()?.toSet() == expected) {
            "Restore exactly the eight approved mobile assets"
        }
        for (name in expected) {
            val asset = exports.resolve(name)
            check(asset.isFile && !Files.isSymbolicLink(asset.toPath()))
            val digest = MessageDigest.getInstance("SHA-256").digest(asset.readBytes())
            check(digest.joinToString("") { "%02x".format(it) } == hashes[name]) {
                "Unverified export: $name"
            }
        }
    }
}
tasks.named("preBuild") { dependsOn(verifyExports) }

kotlin {
    compilerOptions {
        jvmTarget = org.jetbrains.kotlin.gradle.dsl.JvmTarget.JVM_17
    }
}

flutter {
    source = "../.."
}

dependencies {
    val runtime = file("../../../artifacts/ort.aar")
    if (runtime.exists()) {
        implementation(files(runtime))
    } else {
        implementation("com.microsoft.onnxruntime:onnxruntime-android:1.32.0")
    }
    implementation("androidx.exifinterface:exifinterface:1.4.2")
}
