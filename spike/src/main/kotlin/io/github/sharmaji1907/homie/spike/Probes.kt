package io.github.sharmaji1907.homie.spike

import android.app.ActivityManager
import android.content.Context
import android.content.pm.PackageManager
import android.database.sqlite.SQLiteDatabase
import android.os.Build
import android.system.Os
import android.system.OsConstants
import androidx.sqlite.driver.bundled.BundledSQLiteDriver
import java.io.File
import kotlin.random.Random

/** Week-0 measurements that need no microphone. Each returns lines for the report. */
object Probes {
    fun phoneFacts(context: Context): List<String> {
        val am = context.getSystemService(ActivityManager::class.java)
        val mem = ActivityManager.MemoryInfo().also(am::getMemoryInfo)
        val meminfo = File("/proc/meminfo").readLines().firstOrNull { it.startsWith("MemTotal") }
        return listOf(
            "Model: ${Build.MANUFACTURER} ${Build.MODEL} (${Build.DEVICE})",
            "Android ${Build.VERSION.RELEASE}, API ${Build.VERSION.SDK_INT}, patch ${Build.VERSION.SECURITY_PATCH}",
            "Chip: ${Build.SOC_MANUFACTURER} ${Build.SOC_MODEL}",
            "ABIs: ${Build.SUPPORTED_ABIS.joinToString()}",
            "Page size: ${Os.sysconf(OsConstants._SC_PAGESIZE)} bytes",
            "RAM: ${mem.totalMem / MIB} MiB total, ${mem.availMem / MIB} MiB free; $meminfo",
            "App heap: memoryClass ${am.memoryClass} MiB, largeMemoryClass ${am.largeMemoryClass} MiB",
            "Low-RAM device: ${am.isLowRamDevice}",
            "Play services present: ${isInstalled(context, "com.google.android.gms")}",
            "Android System Intelligence present: ${isInstalled(context, "com.google.android.as")}",
        )
    }

    fun platformSqlite(context: Context): List<String> {
        val dir = File(context.cacheDir, "platform").apply { deleteRecursively() }.apply { mkdirs() }
        val db = SQLiteDatabase.openOrCreateDatabase(File(dir, "t.db"), null)
        return try {
            val version =
                db.rawQuery("select sqlite_version()", null).use {
                    it.moveToFirst()
                    it.getString(0)
                }
            listOf(
                "Platform SQLite $version",
                "  fts5: " + attempt { db.execSQL("create virtual table f5 using fts5(x)") },
                "  fts4: " + attempt { db.execSQL("create virtual table f4 using fts4(x)") },
                "  VACUUM INTO: " + attempt { db.execSQL("vacuum into '${File(dir, "copy.db").path}'") },
            )
        } finally {
            db.close()
            dir.deleteRecursively()
        }
    }

    fun bundledSqlite(context: Context): List<String> {
        val dir = File(context.cacheDir, "bundled").apply { deleteRecursively() }.apply { mkdirs() }
        val conn = BundledSQLiteDriver().open(File(dir, "t.db").path)

        fun exec(sql: String) = conn.prepare(sql).use { it.step() }
        return try {
            val version =
                conn.prepare("select sqlite_version()").use {
                    it.step()
                    it.getText(0)
                }
            listOf(
                "Bundled SQLite $version",
                "  fts5: " + attempt { exec("create virtual table f5 using fts5(x)") },
                "  VACUUM INTO: " + attempt { exec("vacuum into '${File(dir, "copy.db").path}'") },
            )
        } finally {
            conn.close()
            dir.deleteRecursively()
        }
    }

    /** Edit distance from one query to 3,000 made-up phonetic keys: the "scan or FTS5" question. */
    fun scanSpeed(): List<String> {
        val random = Random(42)
        val letters = "bcdfghjklmnprstvyz"
        val keys = List(3000) { String(CharArray(random.nextInt(3, 9)) { letters[random.nextInt(letters.length)] }) }
        val timesMs =
            List(21) {
                val start = System.nanoTime()
                keys.minOf { editDistance("crgr", it) }
                (System.nanoTime() - start) / 1e6
            }.sorted()
        return listOf("Scan of 3,000 keys: median %.2f ms, worst %.2f ms".format(timesMs[10], timesMs.last()))
    }

    private fun editDistance(
        a: String,
        b: String,
    ): Int {
        var prev = IntArray(b.length + 1) { it }
        for (i in 1..a.length) {
            val cur = IntArray(b.length + 1).also { it[0] = i }
            for (j in 1..b.length) {
                val cost = if (a[i - 1] == b[j - 1]) 0 else 1
                cur[j] = minOf(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + cost)
            }
            prev = cur
        }
        return prev[b.length]
    }

    private fun isInstalled(
        context: Context,
        pkg: String,
    ): Boolean =
        try {
            context.packageManager.getPackageInfo(pkg, 0)
            true
        } catch (_: PackageManager.NameNotFoundException) {
            false
        }

    private fun attempt(block: () -> Unit): String =
        try {
            block()
            "yes"
        } catch (e: Exception) {
            "no (${e.message?.take(80)})"
        }

    private const val MIB = 1024 * 1024
}
