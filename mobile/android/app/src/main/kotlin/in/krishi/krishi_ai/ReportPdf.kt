package `in`.krishi.krishi_ai

import android.graphics.*
import android.graphics.pdf.PdfDocument
import android.graphics.pdf.PdfRenderer
import android.os.ParcelFileDescriptor
import java.io.File
import android.text.Layout
import android.text.StaticLayout
import android.text.TextPaint
import java.io.ByteArrayOutputStream

/** Android's text shaper uses the same Indic fallback fonts as the system UI. */
object ReportPdf {
    /** Rasterize the actual document for preview. Remove the private scratch file on every exit. */
    fun preview(cache: File, bytes: ByteArray): List<ByteArray> {
        val file = File.createTempFile("report-", ".pdf", cache)
        try {
            file.writeBytes(bytes)
            val descriptor = ParcelFileDescriptor.open(file, ParcelFileDescriptor.MODE_READ_ONLY)
            val renderer = try {
                PdfRenderer(descriptor)
            } catch (failure: Exception) {
                descriptor.close()
                throw failure
            }
            try {
                return List(renderer.pageCount) { number ->
                    val page = renderer.openPage(number)
                    try {
                        val image = Bitmap.createBitmap(page.width, page.height, Bitmap.Config.ARGB_8888)
                        try {
                            image.eraseColor(Color.WHITE)
                            page.render(image, null, null, PdfRenderer.Page.RENDER_MODE_FOR_DISPLAY)
                            ByteArrayOutputStream().apply {
                                check(image.compress(Bitmap.CompressFormat.PNG, 100, this))
                            }.toByteArray()
                        } finally {
                            image.recycle()
                        }
                    } finally {
                        page.close()
                    }
                }
            } finally {
                renderer.close()
            }
        } finally {
            file.delete()
        }
    }

    fun render(text: String, photo: String?, overlay: ByteArray?): ByteArray {
        val body = TextPaint(Paint.ANTI_ALIAS_FLAG).apply {
            textSize = 15f
            color = Color.rgb(22,58,42)
        }
        val layout = StaticLayout.Builder.obtain(text,0,text.length,body,510)
            .setLineSpacing(4f,1.1f).setAlignment(Layout.Alignment.ALIGN_NORMAL).build()
        val images = listOfNotNull(
            photo?.let { BitmapFactory.decodeFile(it, BitmapFactory.Options().apply { inSampleSize=2 }) },
            overlay?.let { BitmapFactory.decodeByteArray(it,0,it.size) }
        )
        try {
            val pdf = PdfDocument()
            try {
                var line = 0
                var number = 1
                while (line < layout.lineCount) {
                    val page = pdf.startPage(PdfDocument.PageInfo.Builder(595,842,number).create())
                    val c = page.canvas
                    val title = Paint(Paint.ANTI_ALIAS_FLAG).apply { color=Color.rgb(18,65,44) }
                    c.drawRect(0f,0f,595f,84f,title)
                    title.color = Color.WHITE
                    title.textSize = 26f
                    c.drawText("CropSentry",42f,53f,title)
                    title.textSize = 13f
                    c.drawText("# $number",510f,52f,title)
                    var top = 110
                    if (number == 1 && images.isNotEmpty()) {
                        for ((index,image) in images.withIndex()) {
                            val width = 510f/images.size
                            val scale = minOf((width-8)/image.width,196f/image.height)
                            val left = 42f+width*index+(width-image.width*scale)/2
                            c.drawBitmap(image,null,RectF(left,110f,left+image.width*scale,110f+image.height*scale),null)
                        }
                        top = 330
                    }
                    val offset = layout.getLineTop(line)
                    var end = line+1
                    while (end<layout.lineCount && layout.getLineBottom(end)-offset+top<=800) end++
                    c.save()
                    c.translate(42f,top.toFloat()-offset)
                    c.clipRect(0,offset,510,layout.getLineBottom(end-1))
                    layout.draw(c)
                    c.restore()
                    pdf.finishPage(page)
                    line = end
                    number++
                }
                return ByteArrayOutputStream().apply { pdf.writeTo(this) }.toByteArray()
            } finally {
                pdf.close()
            }
        } finally {
            images.forEach { it.recycle() }
        }
    }
}
