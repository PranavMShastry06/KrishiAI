package `in`.krishi.krishi_ai

import android.app.Activity
import android.content.Intent
import io.flutter.embedding.android.FlutterActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.plugin.common.MethodChannel

class MainActivity : FlutterActivity() {
    private var pending: Pair<String, MethodChannel.Result>? = null
    private val saveReport = 7241

    override fun configureFlutterEngine(engine: FlutterEngine) {
        super.configureFlutterEngine(engine)
        MethodChannel(engine.dartExecutor.binaryMessenger, "krishi/reports")
            .setMethodCallHandler { call, result ->
                val text = call.argument<String>("text")
                when {
                    call.method != "save" -> result.notImplemented()
                    pending != null || text.isNullOrBlank() ->
                        result.error("invalid", "No report or save in progress", null)
                    else -> {
                        pending = text to result
                        try {
                            startActivityForResult(Intent(Intent.ACTION_CREATE_DOCUMENT).apply {
                                addCategory(Intent.CATEGORY_OPENABLE)
                                type = "text/plain"
                                putExtra(Intent.EXTRA_TITLE, "Krishi-${System.currentTimeMillis()}.txt")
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
                    it.write(text.toByteArray(Charsets.UTF_8))
                }
                result.success(true)
            } catch (e: Exception) {
                result.error("write", e.message, null)
            }
        }.start()
    }
}
