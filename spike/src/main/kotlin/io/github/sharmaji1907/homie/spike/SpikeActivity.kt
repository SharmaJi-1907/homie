package io.github.sharmaji1907.homie.spike

import android.Manifest
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import android.os.Bundle
import android.speech.RecognitionListener
import android.speech.RecognitionSupport
import android.speech.RecognitionSupportCallback
import android.speech.RecognizerIntent
import android.speech.SpeechRecognizer
import android.speech.tts.TextToSpeech
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.annotation.RequiresApi
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import java.io.File
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import kotlin.concurrent.thread

/**
 * Week-0 test app. Every line shown is also appended to spike-report.txt in the app's external
 * files folder, so it can be pulled with adb. Uses only the on-device recogniser.
 */
class SpikeActivity : ComponentActivity() {
    private val lines = mutableStateListOf<String>()
    private val report by lazy { File(getExternalFilesDir(null), "spike-report.txt") }
    private var tts: TextToSpeech? = null
    private var recognizer: SpeechRecognizer? = null
    private var pendingListen: (() -> Unit)? = null

    private val askMic =
        registerForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
            if (granted) pendingListen?.invoke() else log("Microphone permission refused")
            pendingListen = null
        }

    @OptIn(ExperimentalLayoutApi::class)
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            MaterialTheme {
                Surface(Modifier.fillMaxSize()) {
                    Column(Modifier.safeDrawingPadding().padding(12.dp)) {
                        FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            Button(onClick = ::runQuickTests) { Text("1. Quick tests") }
                            Button(onClick = {
                                checkEngineA("hi-IN")
                                checkEngineA("en-IN")
                            }) { Text("2. Engine A") }
                            Button(onClick = { listen("hi-IN") }) { Text("Listen hi-IN") }
                            Button(onClick = { listen("en-IN") }) { Text("Listen en-IN") }
                            Button(onClick = { listen("hi-IN", switchToEnglish = true) }) { Text("hi-IN + switch") }
                            Button(onClick = { listen("hi-IN", bias = true) }) { Text("hi-IN + names") }
                            Button(onClick = ::checkTts) { Text("3. Hindi voice") }
                            Button(onClick = ::speakHindi) { Text("Speak") }
                            Button(onClick = ::downloadHindiPack) { Text("Get hi-IN pack") }
                        }
                        LazyColumn(Modifier.padding(top = 8.dp)) {
                            items(lines) { Text(it, style = MaterialTheme.typography.bodyMedium) }
                        }
                    }
                }
            }
        }
        log("Report file: ${report.path}")
    }

    override fun onDestroy() {
        recognizer?.destroy()
        tts?.shutdown()
        super.onDestroy()
    }

    private fun log(line: String) {
        runOnUiThread { lines.add(0, line) }
        val time = SimpleDateFormat("yyyy-MM-dd HH:mm:ss", Locale.ROOT).format(Date())
        report.appendText("$time  $line\n")
    }

    private fun runQuickTests() {
        thread {
            val results =
                Probes.phoneFacts(this) + Probes.platformSqlite(this) + Probes.bundledSqlite(this) + Probes.scanSpeed()
            results.forEach(::log)
        }
    }

    private fun checkEngineA(language: String) {
        val available = SpeechRecognizer.isOnDeviceRecognitionAvailable(this)
        log("Engine A on-device recogniser available: $available")
        if (!available) return
        if (Build.VERSION.SDK_INT < 33) {
            log("checkRecognitionSupport needs Android 13; try Listen directly")
            return
        }
        checkSupport(language)
    }

    @RequiresApi(33)
    private fun checkSupport(language: String) {
        val r = SpeechRecognizer.createOnDeviceSpeechRecognizer(this)
        r.checkRecognitionSupport(
            recognizeIntent(language),
            mainExecutor,
            object : RecognitionSupportCallback {
                override fun onSupportResult(s: RecognitionSupport) {
                    log(
                        "$language installed=${language in s.installedOnDeviceLanguages} " +
                            "pending=${language in s.pendingOnDeviceLanguages} " +
                            "supported=${language in s.supportedOnDeviceLanguages}",
                    )
                    log("All installed on-device: ${s.installedOnDeviceLanguages}")
                    r.destroy()
                }

                override fun onError(error: Int) {
                    log("$language support check error $error")
                    r.destroy()
                }
            },
        )
    }

    private fun downloadHindiPack() {
        if (Build.VERSION.SDK_INT < 33) {
            log("Pack download from the app needs Android 13; use Settings > Speech")
            return
        }
        val r = SpeechRecognizer.createOnDeviceSpeechRecognizer(this)
        r.triggerModelDownload(recognizeIntent("hi-IN"))
        log("Asked Android to download the hi-IN speech pack")
        r.destroy()
    }

    private fun recognizeIntent(language: String) =
        Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
            .putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            .putExtra(RecognizerIntent.EXTRA_LANGUAGE, language)

    private fun listen(
        language: String,
        switchToEnglish: Boolean = false,
        bias: Boolean = false,
    ) {
        if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) {
            pendingListen = { listen(language, switchToEnglish, bias) }
            askMic.launch(Manifest.permission.RECORD_AUDIO)
            return
        }
        if (!SpeechRecognizer.isOnDeviceRecognitionAvailable(this)) {
            log("Engine A not available on this phone")
            return
        }
        val intent =
            recognizeIntent(language)
                .putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, true)
                .putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 5)
        if (switchToEnglish && Build.VERSION.SDK_INT >= 34) {
            intent.putExtra(RecognizerIntent.EXTRA_ENABLE_LANGUAGE_SWITCH, RecognizerIntent.LANGUAGE_SWITCH_BALANCED)
            intent.putStringArrayListExtra(
                RecognizerIntent.EXTRA_LANGUAGE_SWITCH_ALLOWED_LANGUAGES,
                arrayListOf("hi-IN", "en-IN"),
            )
        }
        if (bias && Build.VERSION.SDK_INT >= 33) {
            // Made-up household words for the test; never a real inventory.
            intent.putStringArrayListExtra(
                RecognizerIntent.EXTRA_BIASING_STRINGS,
                arrayListOf("almirah", "patti", "dabba", "peti", "charger", "tijori", "khana"),
            )
        }
        recognizer?.destroy()
        val r = SpeechRecognizer.createOnDeviceSpeechRecognizer(this)
        recognizer = r
        var endAt = 0L
        r.setRecognitionListener(
            object : RecognitionListener {
                override fun onReadyForSpeech(params: Bundle?) = log("[$language] speak now")

                override fun onBeginningOfSpeech() = Unit

                override fun onRmsChanged(rmsdB: Float) = Unit

                override fun onBufferReceived(buffer: ByteArray?) = Unit

                override fun onEndOfSpeech() {
                    endAt = System.currentTimeMillis()
                }

                override fun onError(error: Int) =
                    log("[$language] error $error (7 = nothing heard, 13 = pack missing)")

                override fun onPartialResults(partialResults: Bundle?) = Unit

                override fun onEvent(
                    eventType: Int,
                    params: Bundle?,
                ) = Unit

                override fun onResults(results: Bundle?) {
                    val latency = if (endAt > 0) System.currentTimeMillis() - endAt else -1
                    val texts = results?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION).orEmpty()
                    val scores = results?.getFloatArray(SpeechRecognizer.CONFIDENCE_SCORES)
                    log("[$language] ${texts.size} hypotheses, $latency ms after speech ended")
                    texts.forEachIndexed { i, text ->
                        log("   ${i + 1}. ${script(text)} ${scores?.getOrNull(i) ?: "-"}: $text")
                    }
                }
            },
        )
        r.startListening(intent)
    }

    private fun script(text: String) = if (text.any { it in 'ऀ'..'ॿ' }) "DEVA" else "LATN"

    private fun checkTts() {
        tts?.shutdown()
        tts =
            TextToSpeech(this) { status ->
                val engine = tts ?: return@TextToSpeech
                if (status != TextToSpeech.SUCCESS) {
                    log("Text to speech failed to start")
                    return@TextToSpeech
                }
                log("TTS engine: ${engine.defaultEngine}")
                val hindi = engine.voices.orEmpty().filter { it.locale.language == "hi" }
                if (hindi.isEmpty()) log("No Hindi voices")
                hindi.sortedBy { it.isNetworkConnectionRequired }.forEach {
                    val missing = TextToSpeech.Engine.KEY_FEATURE_NOT_INSTALLED in it.features
                    log(
                        "Hindi voice ${it.name}: network=${it.isNetworkConnectionRequired} notInstalled=$missing q=${it.quality}",
                    )
                }
            }
    }

    private fun speakHindi() {
        val engine = tts ?: return log("Tap 'Hindi voice' first")
        val local =
            engine.voices.orEmpty().firstOrNull {
                it.locale.language == "hi" &&
                    !it.isNetworkConnectionRequired &&
                    TextToSpeech.Engine.KEY_FEATURE_NOT_INSTALLED !in it.features
            } ?: return log("No local Hindi voice; Homie would stay silent")
        engine.voice = local
        engine.speak("चार्जर अलमारी के ऊपर वाले खाने में है।", TextToSpeech.QUEUE_FLUSH, null, "spike")
        log("Spoke with ${local.name}")
    }
}
