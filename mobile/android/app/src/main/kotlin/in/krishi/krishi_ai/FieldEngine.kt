package `in`.krishi.krishi_ai

import ai.onnxruntime.*
import android.content.Context
import android.graphics.*
import androidx.exifinterface.media.ExifInterface
import org.json.JSONObject
import java.io.File
import java.nio.FloatBuffer
import java.util.UUID
import kotlin.math.max

/** All operations run on one worker. Only the current crop occupies native memory. */
class FieldEngine(private val context: Context) {
    private val store = File(context.noBackupFilesDir, "scans").apply { mkdirs() }
    private var current = ""
    private var session: OrtSession? = null

    fun close() {
        session?.close()
        session = null
        current = ""
    }

    private fun model(crop: String): OrtSession {
        if (crop != current) {
            close()
            val bytes = context.assets.open("$crop.onnx").use { it.readBytes() }
            session = OrtSession.SessionOptions().use {
                it.setIntraOpNumThreads(2)
                // Retain batch normalization for parity with the calibrated tea head.
                if (crop == "tea") it.setOptimizationLevel(OrtSession.SessionOptions.OptLevel.NO_OPT)
                OrtEnvironment.getEnvironment().createSession(bytes, it)
            }
            current = crop
        }
        return requireNotNull(session)
    }

    /** Limit decoded allocation before reading pixels and handle all EXIF rotations/reflections. */
    private fun decode(path: String): Bitmap {
        require(File(path).length() in 1L..10485760L)
        val bounds = BitmapFactory.Options().apply { inJustDecodeBounds = true }
        BitmapFactory.decodeFile(path, bounds)
        require(bounds.outWidth > 0 && bounds.outHeight > 0 &&
            bounds.outWidth.toLong()*bounds.outHeight <= 20000000 &&
            bounds.outMimeType in listOf("image/jpeg","image/png","image/webp"))
        val exif = ExifInterface(path)
        // The platform defaults to zero. Start at full size before computing the divisor.
        val options = BitmapFactory.Options().apply { inSampleSize = 1 }
        while (max(bounds.outWidth,bounds.outHeight)/options.inSampleSize > 2000)
            options.inSampleSize *= 2
        val raw = requireNotNull(BitmapFactory.decodeFile(path, options))
        val transform = Matrix()
        if (exif.isFlipped) transform.postScale(-1f,1f)
        transform.postRotate(exif.rotationDegrees.toFloat())
        val oriented = Bitmap.createBitmap(raw,0,0,raw.width,raw.height,transform,true)
        if (raw !== oriented) raw.recycle()
        return oriented
    }

    private fun classify(crop: String, photo: Bitmap, record: JSONObject) {
        if (crop == "wheat") {
            record.put("status","unsupported")
            return
        }
        val meta = JSONObject(context.assets.open("$crop.json").bufferedReader().use { it.readText() })
        record.put("model",meta.getString("fingerprint"))
        record.put("status","uncertain")
        val w = photo.width
        val h = photo.height
        if (minOf(w,h) < 64) {
            record.put("rejection","size")
            return
        }
        val pixels = IntArray(w*h)
        photo.getPixels(pixels,0,w,0,0,w,h)
        if (!Pixels.usable(pixels,w,h)) {
            record.put("rejection","contrast")
            return
        }
        if (crop == "tea" && !Pixels.plainBacking(pixels,w,h)) {
            record.put("rejection","backing")
            return
        }
        val data = FloatBuffer.wrap(Pixels.tensor(pixels,w,h))
        OnnxTensor.createTensor(OrtEnvironment.getEnvironment(),data,longArrayOf(1,3,224,224)).use { input ->
            model(crop).run(mapOf("image" to input)).use { output ->
                val scores = (output[0].value as Array<*>)[0] as FloatArray
                val similarity = (output[1].value as FloatArray)[0]
                check(scores.size == meta.getJSONArray("labels").length())
                val index = Decision.select(scores, similarity, meta.getDouble("min_similarity"),
                    meta.getDouble("threshold"))
                // Keep raw outputs separate from an accepted prediction, even for a high
                // softmax score on an unfamiliar input. Never infer a pest from a rejection.
                val labels = meta.getJSONArray("labels")
                val values = JSONObject()
                for (i in scores.indices) values.put(labels.getString(i), scores[i].toDouble())
                record.put("diagnostics", JSONObject()
                    .put("scores", values)
                    .put("similarity", similarity.toDouble())
                    .put("min_similarity", meta.getDouble("min_similarity"))
                    .put("threshold", meta.getDouble("threshold")))
                if (index == Decision.UNFAMILIAR) {
                    record.put("rejection","similarity")
                    return
                }
                record.put("confidence", scores.max().toDouble())
                if (index == Decision.LOW_SCORE) {
                    record.put("rejection","score")
                    return
                }
                val label = meta.getJSONArray("labels").getString(index)
                record.put("damage_type",label).put("status","completed")
                val pest = meta.getJSONObject("mapping").getString(label)
                if (pest.isNotBlank()) record.put("pest",pest)
            }
        }
    }

    fun scan(crop: String, path: String, timestamp: String): String {
        require(crop in listOf("rice","maize","soybean","tea","wheat"))
        val photo = decode(path)
        val id = UUID.randomUUID().toString()
        val temp = File(store,".$id")
        val folder = File(store,id)
        try {
            val record = JSONObject().put("crop",crop).put("id",id).put("created_at",timestamp)
                .put("photo",File(folder,"photo.jpg").path)
            classify(crop,photo,record)
            // Only publish a scan after both files have been written successfully.
            check(temp.mkdir())
            File(temp,"photo.jpg").outputStream().use { check(photo.compress(Bitmap.CompressFormat.JPEG,92,it)) }
            File(temp,"record.json").writeText(record.toString())
            check(temp.renameTo(folder))
            return record.toString()
        } finally {
            photo.recycle()
            if (temp.exists()) temp.deleteRecursively()
        }
    }

    /** Recheck only the selected legacy record, never modify it or use a Dart path.
     * Saved JPEGs were re-encoded after inference. Do not replace the historical decision.
     */
    fun recheck(id: String): String? {
        require(UUID.fromString(id).toString() == id)
        val folder = File(store, id)
        val old = JSONObject(File(folder, "record.json").readText())
        val crop = old.getString("crop")
        require(crop in listOf("rice", "maize", "soybean", "tea") && old.getString("id") == id)
        if (old.optString("status") != "uncertain" || old.has("rejection")) return null
        val bitmap = decode(File(folder, "photo.jpg").path)
        val replay = JSONObject()
        try {
            classify(crop, bitmap, replay)
        } finally {
            bitmap.recycle()
        }
        if (old.optString("model") != replay.getString("model") || !replay.has("rejection")) return null
        return JSONObject().put("rejection", replay.getString("rejection"))
            .put("diagnostics", replay.optJSONObject("diagnostics")).put("replay", true).toString()
    }

    fun history() = store.listFiles().orEmpty().filter { it.isDirectory && !it.isHidden }
        .sortedByDescending { it.lastModified() }.mapNotNull { folder ->
            // Isolate interrupted or corrupt records. Never follow paths supplied by JSON.
            try {
                val item = JSONObject(File(folder, "record.json").readText())
                val id = item.getString("id")
                if (UUID.fromString(id).toString() != folder.name || id != folder.name ||
                    item.getString("crop") !in listOf("rice","maize","soybean","tea","wheat") ||
                    item.getString("status") !in listOf("completed","unsupported","uncertain"))
                    return@mapNotNull null
                if (item.getString("status") == "completed" &&
                    (item.opt("confidence") !is Number || item.optDouble("confidence") !in 0.0..1.0)) return@mapNotNull null
                val photo = File(folder, "photo.jpg")
                if (photo.isFile) item.put("photo", photo.path) else item.remove("photo")
                item.toString()
            } catch (_: java.io.IOException) { null }
              catch (_: org.json.JSONException) { null }
              catch (_: IllegalArgumentException) { null }
        }

    /** Explicit, repeatable guest import. Publish only complete folders. */
    fun importShared(shared: Context): Int {
        val source = File(shared.noBackupFilesDir, "scans")
        require(source != store)
        var copied = 0
        for (record in FieldEngine(shared).history()) {
            val id = JSONObject(record).getString("id")
            val target = File(store, id)
            if (target.exists()) continue
            val temp = File(store, ".import-${UUID.randomUUID()}")
            try {
                check(temp.mkdir())
                for (name in listOf("photo.jpg", "record.json")) {
                    val file = File(File(source, id), name)
                    if (file.isFile) file.copyTo(File(temp, name))
                }
                check(File(temp, "record.json").isFile && temp.renameTo(target))
                target.setLastModified(File(source, id).lastModified())
                copied++
            } finally {
                if (temp.exists()) temp.deleteRecursively()
            }
        }
        return copied
    }

    fun delete(id: String): Boolean {
        require(UUID.fromString(id).toString() == id)
        return File(store,id).deleteRecursively()
    }
}
