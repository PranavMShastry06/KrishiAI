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
        val options = BitmapFactory.Options()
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
        val pixels = IntArray(w*h)
        photo.getPixels(pixels,0,w,0,0,w,h)
        if (!Pixels.usable(pixels,w,h)) return
        val data = FloatBuffer.wrap(Pixels.tensor(pixels,w,h))
        OnnxTensor.createTensor(OrtEnvironment.getEnvironment(),data,longArrayOf(1,3,224,224)).use { input ->
            model(crop).run(mapOf("image" to input)).use { output ->
                val scores = (output[0].value as Array<*>)[0] as FloatArray
                val similarity = (output[1].value as FloatArray)[0]
                require(scores.size == meta.getJSONArray("labels").length() &&
                    scores.all { it in 0f..1f } && similarity.isFinite())
                val index = scores.indices.maxBy { scores[it] }
                // Calibration is embedded in the graph. Apply both independent rejection gates.
                if (similarity < meta.getDouble("min_similarity")) return
                record.put("confidence",scores[index].toDouble())
                if (scores[index] < meta.getDouble("threshold")) return
                val label = meta.getJSONArray("labels").getString(index)
                record.put("damage_type",label).put("status","completed")
                val pest = meta.getJSONObject("mapping").getString(label)
                if (pest.isNotBlank()) record.put("pest",pest)
            }
        }
    }

    fun scan(crop: String, path: String, timestamp: String): String {
        require(crop in listOf("rice","maize","soybean","wheat"))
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

    fun history() = store.listFiles().orEmpty().filter { it.isDirectory && !it.isHidden }
        .sortedByDescending { it.lastModified() }.map { File(it,"record.json").readText() }

    fun delete(id: String): Boolean {
        require(UUID.fromString(id).toString() == id)
        return File(store,id).deleteRecursively()
    }
}
