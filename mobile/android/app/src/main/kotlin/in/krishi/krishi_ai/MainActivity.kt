package `in`.krishi.krishi_ai

import android.app.Activity
import android.content.Intent
import io.flutter.embedding.android.FlutterActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.plugin.common.MethodChannel

class MainActivity : FlutterActivity() {
    private var pending: Pair<ByteArray, MethodChannel.Result>? = null
    private val worker = java.util.concurrent.Executors.newSingleThreadExecutor()
    private var activeOwner = -1
    private var engineForOwner: FieldEngine? = null

    // All access runs on the same worker. Never take a directory name from Dart.
    private fun select(owner: Int): FieldEngine {
        require(owner >= 0)
        if (activeOwner != owner) {
            engineForOwner?.close()
            val context = if (owner == 0) applicationContext else
                object : android.content.ContextWrapper(applicationContext) {
                    override fun getNoBackupFilesDir() =
                        java.io.File(baseContext.noBackupFilesDir, "members/$owner")
                }
            engineForOwner = FieldEngine(context)
            activeOwner = owner
        }
        return requireNotNull(engineForOwner)
    }

    override fun onDestroy() {
        worker.execute { engineForOwner?.close() }
        worker.shutdown()
        super.onDestroy()
    }
    private val saveReport = 7241

    override fun configureFlutterEngine(engine: FlutterEngine) {
        super.configureFlutterEngine(engine)
        MethodChannel(engine.dartExecutor.binaryMessenger, "krishi/field")
            .setMethodCallHandler { call, result ->
                worker.execute {
                    try {
                        fun arg(name: String) = requireNotNull(call.argument<String>(name))
                        val owner = call.argument<Int>("owner") ?: 0
                        when (call.method) {
                            // Builds without a private Google services file remain local.
                            "firebaseConfigured" -> result.success(
                                resources.getIdentifier("google_app_id", "string", packageName) != 0
                            )
                            "importGuest" -> {
                                require(owner > 0)
                                result.success(select(owner).importShared(applicationContext))
                            }
                            "scan" -> result.success(select(owner).scan(arg("crop"),arg("path"),arg("timestamp")))
                            "recheck" -> result.success(select(owner).recheck(arg("id")))
                            "history" -> result.success(select(owner).history())
                            "delete" -> result.success(select(owner).delete(arg("id")))
                            "pdf" -> result.success(ReportPdf.render(arg("text"),call.argument("photo"),call.argument("overlay")))
                            "previewPdf" -> result.success(ReportPdf.preview(cacheDir,
                                requireNotNull(call.argument<ByteArray>("bytes"))))
                            else -> result.notImplemented()
                        }
                    } catch (e: Exception) {
                        result.error(if (e is IllegalArgumentException) "invalid" else "unavailable",e.javaClass.simpleName,null)
                    } catch (e: LinkageError) {
                        result.error("unavailable","Native runtime unavailable",null)
                    }
                }
            }
        MethodChannel(engine.dartExecutor.binaryMessenger, "krishi/reports")
            .setMethodCallHandler { call, result ->
                val text = call.argument<String>("text")
                val pdf = call.argument<ByteArray>("pdf")
                when {
                    call.method != "save" -> result.notImplemented()
                    pending != null || (text.isNullOrBlank() && pdf == null) ->
                        result.error("invalid", "No report or save in progress", null)
                    else -> {
                        pending = (pdf ?: requireNotNull(text).toByteArray(Charsets.UTF_8)) to result
                        try {
                            startActivityForResult(Intent(Intent.ACTION_CREATE_DOCUMENT).apply {
                                addCategory(Intent.CATEGORY_OPENABLE)
                                type = if (pdf == null) "text/plain" else "application/pdf"
                                val ext = if (pdf == null) "txt" else "pdf"
                                putExtra(Intent.EXTRA_TITLE, "CropSentry-${System.currentTimeMillis()}.$ext")
                            }, saveReport)
                        } catch (e: Exception) {
                            pending = null
                            result.error("picker", e.message, null)
                        }
                    }
                }
            }
    }

    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        if (requestCode != saveReport) {
            super.onActivityResult(requestCode, resultCode, data)
            return
        }
        val (text, result) = pending ?: return
        pending = null
        if (resultCode != Activity.RESULT_OK) {
            result.success(false)
            return
        }
        Thread {
            try {
                val uri = requireNotNull(data?.data)
                requireNotNull(contentResolver.openOutputStream(uri)).use {
                    it.write(text)
                }
                result.success(true)
            } catch (e: Exception) {
                result.error("write", e.message, null)
            }
        }.start()
    }
}
