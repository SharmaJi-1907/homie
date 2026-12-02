# On-device AI for photo tagging and smart questions (phone only, 6 GB RAM, 2 GB total storage). State on 30 November 2026

Method: every fact below was fetched on 30 Nov 2026 from the source linked as [n] (numbers refer to section 6). "Measured" means a number someone ran on a named device. "Vendor-claimed" means Google or the model maker published it. "Estimate" means my own reasoning from the other numbers, and it is labelled. I did not touch `data/`.

The most important finding first: **Gemma 4 E2B, the obvious on-device model, does not fit the 2 GB budget.** Its LiteRT file is 2.59 GB on its own [2][3], and its GGUF form is 2.84 GB plus a 0.56 GB vision file [15]. The phone has enough RAM for it; the storage cap is what rules it out.

---

## 1. Bottom line

1. **Do not make a generative model the default.** Nothing that is permissively licensed, understands photos, and fits in about 1 GB has been shown to name household items reliably in Hindi on a mid-range phone. No such measurement exists (section 5). Every feature must work with no AI anyway, so build the non-generative path first.
2. **Default photo tagging (no LLM, about 200 MB):** (a) AndroidX Palette for the dominant colour of clothes, Apache-2.0, no AI [43]; (b) ML Kit Image Labeling, about 430 coarse labels, about 5.7 MB, on-device [37][38][39]; (c) SigLIP 2 base image encoder as LiteRT FP16, 185 MB, Apache-2.0, matched against label embeddings that are precomputed on the laptop at build time, so the 1.1 GB text tower never ships [47]; (d) ML Kit Text Recognition with the Devanagari script for labels and packets, about 4 MB per script [40][41]. Every output is a suggestion the person confirms.
3. **Optional tier, off by default, downloaded on Wi-Fi: Qwen3.5-0.8B with vision, Apache-2.0.** About 738 MB as GGUF (Q4_K_M 533 MB plus a 205 MB image projector) [20], or 1.30 GB as the LiteRT-LM VL file [16]. It writes a name and caption for a photo. Expect roughly 10 to 15 seconds per photo on a mid-range CPU (estimate). Its Hindi is weak (MMMLU 44.3, INCLUDE 40.6 for 0.8B against 63.1 and 55.4 for 2B) [18][19], so treat Hindi output as a draft to correct.
4. **Reject for the budget:** Gemma 4 E2B (2.59 GB), Qwen3.5-2B with vision (1.28 GB text plus 0.67 GB projector, about 1.95 GB, or 3.15 GB LiteRT) [17][21], MiniCPM-V 4.7 1B (Q4 641 MB plus a 0.86 to 1.06 GB F16 projector) [23]. Reject for licence: Gemma 3 and 3n (Gemma terms), LFM (custom), Moondream 3 (`license:other`) [28][27].
5. **Smart questions ("which dress colour today"): rule-based over the wardrobe table, with Hindi/Hinglish text templates.** It works offline, costs nothing, is fully private, and cannot hallucinate. Optional weather from Open-Meteo (no key, but free use is non-commercial only and the server may log your IP and coordinates for 90 days) [52][53]. The on-device LLM adds little here for its cost. The online Gemini free tier must be a clearly labelled opt-in that sends only an anonymised list of colours and types, never photos or names, because the free tier lets Google use and human-review the data [54].
6. **Runtime, if the optional tier is built: LiteRT-LM (Apache-2.0, v0.20.0, 23 Nov 2026, Kotlin API marked stable)** [4][5], or llama.cpp (MIT, daily releases, Android arm64 builds) [64][67]. Use the CPU backend on mid-range phones. Google's own model card says the GPU build ran out of memory on a Pixel 8a and advises the CPU backend on Android [17].
7. **Gemini Nano / AICore as an extra tier only.** The model is owned by the OS, so it probably does not count against Homie's 2 GB (my inference, not stated by Google). But device support is limited to recent Pixel, Galaxy S25/S26 and some other flagship-class phones, Hindi support is not documented, and the Prompt API is beta [29][30][31]. Detect with `checkStatus()` and treat it as a bonus.
8. **Heat and battery are real costs.** A 3 to 8B model drove one Snapdragon 8 Gen 3 phone to severe thermal state within 1 to 2 minutes [63]. Small models run in short bursts (one photo) are fine. Never run a model continuously, and never auto-tag a whole gallery in one go.
9. **Non-AI trap that matters more than any model:** from January 2027 Android is rolling out developer verification to all installation sources, including sideloaded APKs. Free "limited distribution" accounts allow up to 50 devices without a government ID [73]. The owner should register before the code goes to the two phones.

---

## 2. Options compared

Speed columns are for a **6 GB mid-range phone**. Unless a row says "measured", the figure is an estimate derived from the nearest measurement. "Sends data" is about the app's use of the option.

### 2a. Runtimes

| Option | Version and date | Licence (code / weights) | Size | GPU/NPU on mid-range | Sends data | Status |
|---|---|---|---|---|---|---|
| LiteRT-LM | v0.20.0, 23 Nov 2026 [5] | Apache-2.0 [7] / per model | Library size not published; model files only | GPU via OpenCL (Mali/Adreno); NPU files exist only for Tensor G5/G6, Qualcomm QCS8275 and Intel, none for common mid-range phone chips [3]; GPU OOM on Pixel 8a [17] | No | Active, 5 releases in 7 weeks [5]; "production-ready" [4] |
| LiteRT (CompiledModel) | Stable on a 6 to 8 week cadence [9] | Apache-2.0 [9] | Not published | NPU vendors listed: Broadcom, Tensor, Intel, MediaTek, Qualcomm, S.LSI [9]; real mid-range support unverified | No | Active |
| MediaPipe LLM Inference API | Its docs page now presents LiteRT-LM as the current path and lists v0.18.0 [11] | Apache-2.0 (not re-checked) | n/a | n/a | No | Superseded in practice. I found no formal deprecation notice, so do not start new work on it |
| llama.cpp | b12858, 30 Nov 2026 [64] | MIT [67] / per model | Not published (estimate: a few MB per ABI) | Android arm64 CPU build and a Snapdragon build with Adreno GPU and Hexagon NPU [64][65]; the NPU path needs Hexagon v73 to v81 and a Docker build [65]; mid-range support not addressed | No | Very active. Vision via mtmd, GGUF + mmproj files |
| MLC LLM | Only a pre-release "v0.1.dev0" on the releases page [69] | Apache-2.0 [68] | Not published | OpenCL on Adreno and Mali [68] | No | Unclear. No dated news on its page; not recommended without more checking |
| ExecuTorch | v1.6.0, 12 Nov 2026 [70] | BSD 3-clause style [71] / per model | Not published | Qualcomm and MediaTek backends exist; not verified here | No | Active, but 1.6.0 has no Android items; the Android work is in 1.3 to 1.4 [70] |
| ONNX Runtime GenAI | 0.15.0, 30 Jul 2026 per a package-index listing [72] | MIT (UNVERIFIED this session: licence fetch failed) | Not published | n/a | No | Android appears to be a build-from-source path [72]; phone vision support unconfirmed |
| ML Kit GenAI (Prompt API etc.) via AICore / Gemini Nano | Prompt API beta [30]; Image Description beta, English only [31] | Not shipped code. ML Kit GenAI Additional Terms apply [32] | Model owned by the OS; download size not stated [30] | Uses the phone's own accelerators | Input and output stay on the device; usage metrics and device info do go to Google [32][33] | Beta, "no SLA or deprecation policy" [30][31] |

### 2b. Models for photo tagging and questions

| Option | Version and date | Licence (code / weights) | Size on disk | RAM | Speed on a 6 GB phone | Hindi | Offline | Verdict |
|---|---|---|---|---|---|---|---|---|
| Palette | 1.1.0, 21 Oct 2026 [43] | Apache-2.0 (AndroidX) | KB | trivial | milliseconds (estimate) | n/a (colour names are your own table) | Yes | **Use** |
| ML Kit Image Labeling | 17.0.9 bundled [39] | Free SDK, Google terms [33]; not open source | +5.7 MB bundled, +0.2 MB via Play services [39] | small | Vendor figure not published; fast (estimate) | Labels are English; map to Hindi yourself | Yes | **Use** as a free first guess. About 430 labels, and "Shirt" and "Bottle" are not among them [38] |
| ML Kit Text Recognition v2, Devanagari | 16.0.1 bundled [41] | Free SDK, Google terms | about 4 MB per script per ABI [41] | small | not published | Devanagari supported (Hindi not named explicitly) [40] | Bundled version: yes | **Use** for labels and packets |
| MediaPipe EfficientNet-Lite0 classifier | n/a [44] | Page states no licence [44]; ImageNet-1k classes (1,000) | Not stated on the page | small | Pixel 6: 10 ms int8 CPU, 23.5 ms float CPU (vendor-claimed) [44] | n/a | Yes | Skip: 1,000 ImageNet classes are poor for clothes and kitchen items, and ImageNet terms say non-commercial research use of the database [51]. Whether this extends to trained weights is unresolved |
| MobileNetV3 image embedder (MediaPipe) | Created 2026-11-18 [45] | Apache-2.0 tag [45] | 4.1 MB [45] | small | Pixel 6: 3.9 ms CPU (vendor-claimed) [45] | n/a | Yes | Good for "find a similar item" (image to image), not for naming. Trained on ImageNet-1K [45] |
| SigLIP 2 base 224 image encoder (LiteRT FP16) | Created 2026-06-25 [47] | Apache-2.0 / Apache-2.0 [47] | 185 MB FP16; no text tower included [47] | not stated (estimate 300 to 500 MB) | Pixel 8a: about 60 ms steady state GPU via CompiledModel; 313 ms CPU via the old TFLite path (vendor card, measured by the converter) [47] | English labels; Hindi text-to-image recall about 28% in Immich's test [50] | Yes | **Use** for zero-shot naming against a fixed label list |
| EmbeddingGemma 2 text+vision 440M (LiteRT-LM) | 29 Sep 2026 [48] | Apache-2.0 [48][49] | 388 MB [48] | 567 MB on Pixel 11 Pro, vendor-claimed [49] | Text+image 119 ms on S26 Ultra GPU (vendor-claimed); 825 ms on Arm CPU Linux [48] | Language list not on the cards [48][49] | Yes | Optional: one model for photo search and similar-item search. Test Hindi/Hinglish queries first |
| Qwen3.5-0.8B with vision, GGUF | Feb 2026 [18] | Apache-2.0 / Apache-2.0 [18][20] | 533 MB + 205 MB = 738 MB [20] | Not measured for this build. LiteRT file: 684 MB to 1.3 GB peak on S25 Ultra [16] | LiteRT text file, Pixel 9 GPU: 32.8 tok/s decode, 2.4 s to first token (measured by the converter) [16]. Photo: 10 to 15 s (estimate) | Weak (MMMLU 44.3) [18] | Yes | **Optional tier** |
| Qwen3.5-0.8B LiteRT-LM files | updated 2026-11-20 [16] | Apache-2.0 | 487 MB text only (4/8-bit); 1.30 GB text+image int8 [16] | see left | Galaxy S25 Ultra CPU: 145.7 tok/s prefill, 46.1 decode, 7 s first token at 1,024 tokens (measured) [16] | Weak | Yes | VL file too big for the budget when GGUF is 738 MB |
| Qwen3.5-2B with vision | Feb 2026 [19] | Apache-2.0 | GGUF Q4_K_M 1.28 GB + 0.67 GB; LiteRT 3.15 GB [17][21] | Galaxy S26 CPU: 2.71 GB peak (measured) [17] | S26 CPU: 567 tok/s prefill, 23 decode (measured, flagship) [17] | Better (MMMLU 63.1) [19] | Yes | Over budget (about 1.95 GB) |
| Gemma 4 E2B | 2 Apr 2026 [12] | Apache-2.0 (blog, HF tag, LiteRT docs agree) [12][14][1] | **2.59 GB** LiteRT [3]; 2.84 GB + 0.56 GB GGUF [15] | S26 Ultra: 1.73 GB CPU, 0.68 GB GPU (measured by Google) [2] | S26 Ultra: 47 tok/s decode CPU, 557 prefill (vendor) [2]. Pixel 7 Pro CPU: about 30 decode, about 400 prefill (measured by independent authors) [60] | "140+ languages" trained; Hindi not named; MMMLU 67.4 [12][13] | Yes | **Does not fit.** Best quality if the budget were 4 GB |
| MiniCPM-V 4.7 1B | Oct 2026 [22] | Apache-2.0 tag [22] | Q4_K_M 641 MB + projector 859 MB to 1.06 GB (F16 only) [23] | no figure | No Android figure; demo on an iPhone [22] | Not stated [22] | Yes | Over budget unless the projector is quantised (untested) |
| SmolVLM2 256M / 500M | HF repo updated 2025 to 2026 [24][25] | Apache-2.0 tag [24][25] | 256M: 125 MB Q4 + 99 MB projector; 500M: 417 MB Q8 + 104 MB projector [25][26] | under 1 GB GPU memory claimed for 256M [78] | No credible phone measurement. Unverified third-party figures: about 7 s per image for 500M [76] | English only on the card [24] | Yes | Smallest generative option, useful only for English captions. Weak at Hindi (estimate) |
| Phi-4-mini | n/a | MIT | about 2.5 GB | n/a | n/a | No Hindi in language list [75] | Yes | Reject (size, no Hindi) |
| Gemma 3 / 3n, LFM, Llama | n/a | Gemma terms / LFM Open License / Llama licence [28][75] | n/a | n/a | n/a | n/a | n/a | Reject (licence) |
| Moondream 3 | Apr 2026 [27] | HF tag `license:other` [27] | 66 GB repo, 9.3B parameters [27] | n/a | n/a | n/a | n/a | Reject (size, licence unverified). Moondream 2 is Apache-2.0 but from 2024 [75] |
| Gemini Nano via ML Kit Prompt API | beta [30] | Not shipped; ML Kit GenAI terms [32] | OS-owned | OS-managed | Vendor: "best on Pixel 10" [34] | Not documented [30][31][34] | Yes (on-device) [34] | Optional bonus on supported phones |
| Rule-based wardrobe logic | n/a | yours | KB | trivial | instant | any language via templates | Yes | **Default** for smart questions |
| Open-Meteo weather | n/a | Data CC BY 4.0; free use non-commercial [52] | n/a | n/a | one HTTP call | n/a | No (needs net) | Optional, off by default |
| Gemini API free tier | models change monthly [56] | Not shipped | n/a | n/a | n/a | Good (estimate) | No | Opt-in only |

---

## 3. Details and evidence

### 3.1 Runtimes

**LiteRT-LM** is Google's maintained path for LLMs on phones. The repo is Apache-2.0 and the Kotlin API is marked "Stable" [4][7]. Releases: v0.18.0 (6 Oct), v0.18.1 (20 Oct), v0.19.0 (2 Nov), v0.19.1 (5 Nov, Gemma 4 vision and audio on the GPU backend), v0.20.0 (23 Nov) [5]. Android use: add `com.google.ai.edge.litertlm:litertlm-android` from Google Maven; build an `EngineConfig` with a model path and `Backend.CPU()`, `GPU()` or `NPU()`; call `engine.initialize()`, which the docs say can take about 10 seconds, so run it off the main thread [6]. Inputs include image bytes or files and audio, for multimodal models [6]. It also supports constrained decoding for strict JSON, which suits "suggestion" output [8]. The library's size on disk, and its minimum Android version, are not published on any page I read [4][6][10]. Measure them.

Two cautions from the model cards. First, the GPU path on mid-range is risky: the Qwen3.5-2B card says "its GPU engine build exhausted available memory" on a Pixel 8a and advises the CPU backend on Android [17]. Second, GPU start-up can be slow: 93 s engine init for the text file on a Galaxy S26 GPU against 19 s on CPU [17]. The NPU model files published for Gemma 4 are compiled per chip (Tensor G5, G6, Qualcomm QCS8275, Intel) [3], and v0.20.0 turned the handwritten NPU components off by default [5]. I found no NPU build for a typical mid-range phone chip, so plan on CPU.

**llama.cpp** is MIT, ships releases almost daily (b12858 on 30 Nov 2026) and publishes Android arm64 builds, including a Snapdragon build with Adreno and Hexagon support [64][67]. The Hexagon path needs a Docker build and specific Hexagon versions (v73, v75, v79, v81) [65]. The demo Android app loads a GGUF from app-private storage and streams tokens through a Kotlin Flow [66]. Vision uses a separate projector file ("mmproj"), which is why the sizes below are two files.

**MLC LLM**: Apache-2.0, supports OpenCL on Adreno and Mali [68], but the releases page shows only a "v0.1.dev0" pre-release [69]. I could not establish its current activity, so I do not recommend it. **ExecuTorch** (BSD, v1.6.0 on 12 Nov 2026) is active but its latest release has no Android items [70][71]. **ONNX Runtime GenAI** has recent releases (0.15.0, 30 Jul 2026) but Android looks like a build-from-source path [72]. Both are reasonable later, neither is easier than LiteRT-LM for this use.

**ML Kit GenAI / AICore / Gemini Nano.**
- Offline: the GenAI APIs process input, inference and output on the device and keep working without a connection [29]. ML Kit's terms say the data and results are not sent to Google servers, but the APIs "may occasionally contact Google servers" for fixes, updated models and accelerator information, and they send performance and utilisation metrics from your app to Google; the app developer must tell users about this [32]. The general ML Kit disclosure lists device model, OS version, package name, latency, input sizes and error codes [33].
- Devices: the Prompt API list covers devices carrying Gemini Nano versions 2, 3 or 4: recent Pixel, Galaxy S25/S26, and some OPPO, Xiaomi, vivo and others, "varies with RAM, OS version and AICore update status" [29]. Task APIs (summarise, rewrite, image description) cover Pixel 9 to 11, Galaxy S25 and S26 and "many" others [29]. An unlocked bootloader is not supported [31][30]. The two phones' make is not known, so this cannot be decided yet.
- Hindi: no page I read names Hindi for Gemini Nano. The Image Description API is **English only** [31]. The ML Kit Speech Recognition API lists Hindi (hi-IN) in both modes but as **beta**, with a higher word error rate possible, and the API itself is alpha [36]. (Speech is another researcher's topic; noted only because it is the same ML Kit family.)
- Image input: the Prompt API accepts up to 10 images with a text prompt in a context window under 4,000 tokens [30].
- Terms: Prompt API is beta with "no SLA or deprecation policy", so behaviour can break [30]. An inference quota per app applies, size not published [30].
- Gemma 4 on AICore is a developer preview that targets Gemini Nano 4 devices "later this year"; on non-AICore phones it falls back to a CPU build "not representative of final production performance" [35].

### 3.2 Why Gemma 4 E2B does not fit, and what it would cost anyway

- Licence is clean: Apache-2.0 per Google's launch post (2 Apr 2026), the Hugging Face tag and the LiteRT-LM page [12][14][1]. The licence link on the model card goes to Google's Gemma 4 page, which I could only reach by a redirect to a non-Google domain (gemma.ai), so I did not read the licence text itself. The three agreeing sources are enough to call it Apache-2.0 for planning, but copy the actual LICENSE text before shipping.
- Size: 2,588,147,712 bytes for the standard LiteRT-LM file [3]. Google's card says the 1.12 GB of embedding parameters are memory-mapped, vision and audio load on demand, and the text weights can be as low as 0.8 GB in memory [2][8]. So RAM is not the issue; the file on disk is. No smaller or lower-bit variant exists [2].
- Speed (vendor-claimed, Galaxy S26 Ultra, 1,024 prefill, 256 decode): CPU 557 tok/s prefill, 46.9 decode, 1.8 s to first token, 1,733 MB; GPU 3,808 prefill, 52.1 decode, 676 MB [1][2]. Raspberry Pi 5: 133 prefill, 7.6 decode, 7.8 s to first token [2].
- Independent measurement: Pixel 7 Pro (12 GB, Tensor G2), LiteRT-LM CPU: about 400 tok/s prefill, about 30 tok/s decode, about 10 s start-up. The authors give no peak RAM, no thermal or battery data, and no mid-range phone [60]. They state a minimum of 8 GB RAM for E2B, which is a stated requirement and not a measurement [60].
- Mid-range: I found **no** measurement of Gemma 4 E2B on a 6 GB mid-range phone. The "2 to 5 tokens per second on mid-range CPU" quoted on dev.to is unsourced and not the author's own test [74]. My estimate is 12 to 25 tok/s decode on a Snapdragon 7-class CPU (derived below).
- Quality: E2B card scores: MMMLU 67.4, MMLU Pro 60.0, MMMU Pro 44.2; 2.3B effective parameters, 5.1B with embeddings; image budgets of 70 to 1,120 tokens per image; audio up to 30 s on E2B [13]. "140+ languages" in pre-training and "35+" out of the box, with Hindi not named on either page [12][13]. Gemma 4 also takes audio, so it could one day do speech recognition, but that is moot at this size.

Conclusion: if the owner later raises the cap, Gemma 4 E2B is the best candidate. Today it is excluded by 0.6 GB or more on the file alone, before speech and photos.

### 3.3 Models that fit

**Qwen3.5-0.8B** (Apache-2.0, family released Feb 2026 [18]). Sizes: GGUF Q4_K_M 532.5 MB, Q3_K_M 470 MB, projector F16 205 MB [20]; LiteRT-LM text-only `mixed48_h1024` 487 MB, `int8` 965 MB, with-vision `VL_int8` 1.30 GB, one 512x512 image per turn turned into 256 tokens [16]. Benchmarks (vision, non-thinking): MMMU 47.4, RealWorldQA 61.6, OCRBench 79.1, MMBench 68.0 [18]. Multilingual (thinking): MMMLU 44.3, INCLUDE 40.6, WMT24++ 27.2 [18]. The card says the family supports 201 languages and dialects [19], without naming Hindi, and calls the 0.8B model suited to "prototyping, task-specific fine-tuning" with a tendency to loop in thinking mode [18]. Use non-thinking mode.

Measured on phones (converter's own card, so measured by the publisher, not independent) [16]:

| Device | Backend | Prefill tok/s | Decode tok/s | First token | Peak memory |
|---|---|---|---|---|---|
| Galaxy S25 Ultra | CPU | 145.7 | 46.1 | 7.05 s | 1,337 MB |
| Galaxy S25 Ultra | GPU (OpenCL) | 1,569 | 67.2 | 0.67 s | 684 MB |
| Pixel 9 | GPU | 431.8 | 32.8 | 2.40 s | 373 MB + 433 MB accelerator |

All three are flagship or near-flagship, 1,024 prefill and 256 decode, text file. Pixel 8a GPU "not verified" [16].

**Qwen3.5-2B** is better at language (MMMLU 63.1, INCLUDE 55.4 in thinking mode; MMMLU 56.9 non-thinking) and vision (OCRBench 85.4) [19], but is about 1.95 GB for GGUF Q4_K_M plus projector [21] and 3.15 GB for the LiteRT VL file [17]. Measured on Galaxy S26 CPU (VL file): 567 tok/s prefill, 23.0 decode, 0.5 s first token, **2.71 GB peak** [17]. That peak alone is close to half the RAM of a 6 GB phone. Excluded.

**MiniCPM-V 4.7 1B** (Apache-2.0 tag): the "1B" shows 2B parameters in its safetensors metadata, the card gives no language list, no benchmark numbers in text, and its only demo is on an iPhone [22]. GGUF Q4_K_M is 641 MB but the only projectors published are F16 (859 MB at "4x" token compression, 1,059 MB full) [23]. Total 1.5 to 1.7 GB. Over budget unless someone quantises the projector.

**SmolVLM2** (Apache-2.0 tag): GGUF 256M is 125 MB (Q4_K_M) plus a 99 MB projector (Q8_0); 500M is 417 MB (Q8_0) plus 104 MB [25][26]. The card lists English only [24]. Phone speed: no credible measurement. Ignore the 7 to 15 s per image figures from a third-party docs page; method and runtime are not stated [76]. The reasonable role is a tiny English-only captioner. For Homie, SigLIP 2 plus the ML Kit labeller covers the same job with less risk.

**Hindi and Hinglish.** No benchmark of a sub-2B local model on Hinglish was found [75]. The only language evidence is general multilingual scores (above) and a 2026 preprint that finds automatic metrics diverge from native-speaker judgement on romanised Hindi and that Hinglish is the best-represented romanised Indic variety [77]. Conclusion: do not rely on a small model to *read* Hinglish typed text or to *write* Hindi. Keep Hindi and Hinglish in app-owned data (names the person confirms, a Hindi/English label table, templates) and use the model for English-language suggestions that a human fixes.

### 3.4 Lighter tagging without an LLM

What each gives, and at what size:

| Need | Best no-LLM answer | Size | Caveat |
|---|---|---|---|
| Colour of a garment | Palette (Apache-2.0) on a centre crop, then nearest named colour from your own English/Hindi table [43] | KB | Palette also picks up background, hand and floor colours. ML Kit Subject Segmentation (beta, offline, about 200 ms on a Pixel 7 Pro) can mask the garment first [42], but its download size is not stated |
| Category ("dress", "jeans", "shoe", "bottle") | ML Kit Image Labeling: about 430 labels including Dress, Jeans, Jacket, Shoe, Sneakers, Scarf, Couch, Shelf, Cookware and bakeware, Fruit, Bread [38] | +5.7 MB [39] | Coarse. "Shirt" and "Bottle" are missing [38]. No Hindi. Free but Google terms; metrics are sent to Google unless you check the exact SDK data flow [33] |
| A finer name from a list you control | SigLIP 2 base image encoder (LiteRT FP16, 185 MB) compared with text embeddings of your own label list (for example "kurta", "saree", "dupatta", "steel tiffin", "pressure cooker"), precomputed on the laptop and shipped as a small file [47] | 185 MB (int8 would be about half, untested) | Only finds labels you list. Quality on Indian household items is unmeasured. The card ships no text tower [47]. Precomputing sidesteps the 1.1 GB text tower and the weak Hindi text-to-image recall of about 28% reported by Immich [50] |
| Photo search by words ("red kurta") | Text search over names the person confirmed, plus optional EmbeddingGemma 2 text+vision 440M, 388 MB, int4/int8, Apache-2.0 [48] | 388 MB | Its Hindi retrieval quality is not published on the cards [48][49]. Test before relying on it |
| Packet or label text | ML Kit Text Recognition v2 with Devanagari and Latin | about 4 MB each [41] | Handwriting and curved packaging are weak. No benchmark on Hindi packets was found |
| "Find a similar item" | MediaPipe ImageEmbedder MobileNetV3-small, 4.1 MB, Apache-2.0 [45] | 4 MB | Image to image only |

Licence flags on the weights. SigLIP 2 weights: Apache-2.0 [47]. MobileNetV3 (timm) is tagged Apache-2.0 with the dataset tag `imagenet-1k` [46]. ImageNet's terms of access limit the *database* to non-commercial research and education [51]; whether weights trained on it inherit that is unresolved in the sources I found, and the model cards do not say. Homie is a private, non-commercial household app, which lowers the risk, but the project rule is "permissive only", so prefer SigLIP 2 (web-scale data, explicit Apache-2.0) and the MediaPipe embedder only as a similarity helper. MobileCLIP is research-only and stays out, as the earlier report found [50].

Which gives a useful suggestion at under 100 MB? Palette plus ML Kit labelling plus OCR is about 15 MB in total and gives a colour and a coarse category and printed text. A name needs either SigLIP 2 (185 MB, a little over 100 MB) or a generative model. So the answer to "under 100 MB" is: colour and category yes, specific name only roughly.

### 3.5 "Which colour dress should I wear today?"

**(a) Rules over the wardrobe table (recommended).** Inputs Homie already holds: colour, type, last worn, occasion tags, clean or wash state, optionally temperature. Scoring: not worn in N days, matches today's occasion, suits the weather band (cold, mild, hot, rain), avoids repeating yesterday's colour, simple colour-pair table for top and bottom. Output is a ranked list of two or three garments with a one-line reason in templated Hindi, Hinglish or English. Strengths: works offline, deterministic, testable, instant, private, no new storage. It satisfies "every feature must also work with no AI". Weakness: it cannot answer free-form questions like "what goes with a blue saree for a wedding".

*Weather (optional):* Open-Meteo needs no API key for non-commercial use [53], the data are CC BY 4.0 [52], and free limits are 600 calls a minute, 5,000 an hour and 10,000 a day [52]. **What it sends:** your request includes latitude and longitude, and the operator says free-API server logs may hold IP addresses and "geographical coordinates" and are deleted after 90 days [52]. So the weather call tells a third party roughly where the house is. Mitigations: off by default, a clear switch, use a coarse city-level coordinate the person picks, and cache one day. Free use is non-commercial only [52]; fine for a family app, but anyone redistributing Homie as a product needs a paid key. The CC BY attribution must be shown.

**(b) On-device small LLM.** It can phrase answers and understand free-form questions in English. It would be Qwen3.5-0.8B (or SmolLM-class), with weak Hindi (see 3.3). Measured decode on mid-range phones with llama.cpp CPU, self-reported GitHub projects: Snapdragon 7 Gen 3 (8 GB), Qwen2.5-1.5B Q4_K_M 14.2 tok/s and Llama-3.2-1B Q4_K_M 14.0 tok/s; Dimensity 8350 Ultra (8 GB) 15.0 tok/s; Helio P35 (4 GB) 4.4 tok/s [62]. On a Snapdragon 8 Gen 3 flagship: Qwen3-1.7B Q4_K_M 31 tok/s decode, 134 tok/s prefill, 2.5 GB peak RSS [63]. A 100-token answer therefore takes about 7 s plus prompt processing on a 7-class chip (estimate). Privacy: perfect, nothing leaves. Risk: it may invent garments, and at 0.8B it will mishandle Hinglish. Use it only as a phrasing layer over the rule engine's picks, if at all.

**(c) Online free LLM APIs, only on Wi-Fi.**
- Gemini API free tier: requires a Google AI Studio key tied to a project [55]; limits are per project and per model, and the rate-limit page I could read listed numbers for only one model [55], so I cannot give current per-model figures. Models on the free tier change quickly: Gemini 2.5 Flash and 2.5 Pro are marked deprecated with requests rerouted on 1 Dec 2026 [56]. India is on the available-regions list [57] (the page does not distinguish free from paid).
- **Data use: for every free-tier model the pricing page says "Used to improve our products: Yes"** [56]. The terms say Google uses submitted content and responses to improve products and machine learning, **human reviewers may read and annotate inputs and outputs** (after disconnecting them from the account and key), and "Do not submit sensitive, confidential, or personal information to the Unpaid Services" [54]. You must be 18 or older and the services must not be used in apps likely to be accessed by under-18s [54]. In the EEA, Switzerland and UK only paid services may be used [54].
- Practical consequences: (1) send only an anonymised summary built from the wardrobe table, such as "3 tops: red cotton, blue linen..., weather: 31 C, occasion: wedding", never photos, item names, place names or the household's name. (2) Show exactly what will be sent before sending. (3) An API key shipped inside an APK can be extracted. With two phones, have the owner paste their own key into a settings field and keep it in Android's encrypted storage. (4) Quota is shared by both phones.
- Hindi/Hinglish quality: not measured here. Large cloud models generally handle Hinglish far better than a 0.8B local one (my estimate; no benchmark source).
- Other free options: third-party roundups dated Aug to Nov 2026 give Groq free tier about 30 requests a minute and 1,000 a day on its open models, OpenRouter ":free" models 20 requests a minute and 50 a day, Cloudflare Workers AI 10,000 neurons a day [58][59]. These are secondary sources, they warn that free providers may log prompts or train on them, and sources disagree on Mistral [58]. I did not verify any of them against the providers' own pages. None is better than Gemini on privacy. Each is a different third party receiving the same data.

### 3.6 Storage plan against the 2 GB cap

Everything below the "default" line is arithmetic on the sizes cited above, and the app and runtime sizes are estimates until measured.

| Item | Default tier | With optional tier (Qwen3.5-0.8B VL GGUF) | Basis |
|---|---|---|---|
| App incl. ML Kit bundled (labeler 5.7 MB, two OCR scripts about 8 MB) and LiteRT runtime | about 50 MB (estimate) | about 60 MB (estimate) | [39][41]; runtime size not published |
| SigLIP 2 image encoder FP16 plus label embeddings | 185 MB + about 3 MB | 188 MB (keep, it is faster for first guess) | [47] |
| Optional VL model | 0 | 738 MB | [20] |
| Speech model | 100 to 200 MB | 100 to 200 MB | brief |
| Database | under 20 MB (estimate) | under 20 MB | |
| Photos | 500 MB to 1 GB | cap at about 500 to 600 MB | A 1,280 px JPEG at moderate quality is roughly 150 to 300 KB (estimate), so 500 MB is about 1,700 to 3,300 photos |
| **Total** | **about 0.9 to 1.5 GB** | **about 1.6 to 1.9 GB** | leaves little slack in the optional tier |

Download models after install, to app-private storage, so the APK stays small and a model can be deleted from a settings screen. Count the model download cache and any temporary copy during download: a 738 MB file can briefly need 2x space if it is unpacked or copied.

---

## 4. Traps

**Licence**
- Gemma 4 is Apache-2.0, but Gemma 3 and 3n carry the Gemma terms, and LiteRT-community repos still tag Gemma 3 files `gemma` [28]. Check the tag of every file you download. Many `litert-community` repos are tagged `other` (all LFM models) [28]. Do not ship those.
- The quantised copies on Hugging Face are re-uploads by third parties (for example Unsloth, ggml-org, litert-community). The licence on the re-upload mirrors the base model's but is the uploader's claim. Pin to the maker's repo for the licence text and record the commit hash.
- Qualcomm SDK libraries for NPU builds are "downloaded separately under their own terms" [2]. Avoid NPU builds, which also removes this question.
- ML Kit and AICore are not shipped code, but their terms bind you: the GenAI Additional Terms [32], usage metrics sent to Google, and the duty to tell users [32][33].
- ImageNet-trained classifiers (EfficientNet-Lite, MobileNetV3): the dataset terms are non-commercial research [51]. Unresolved for weights. Prefer SigLIP 2.
- Moondream 3 and other `license:other` models are not shippable until the text is read [27].
- Open-Meteo free use is non-commercial [52]. CC BY 4.0 needs attribution.

**Privacy**
- ML Kit bundled APIs still send usage metrics and diagnostics identifiers to Google [33]. If "nothing leaves the phone by default" is a hard rule, either accept this and state it, or skip ML Kit and use SigLIP 2 plus Palette only (both are plain files with no Google network code). Decide this explicitly. I could not confirm from the page whether the *bundled* image labeler contacts Google, only that the general disclosure lists data for "all features" [33].
- Gemini free tier: human review and training on your data [54]. Open-Meteo: coordinates and IP logged for 90 days [52]. Both need an explicit opt-in screen that shows the exact payload.
- AICore may download models and fetch updates over the network [32][30]. Make that visible.

**Size**
- Gemma 4 E2B is 2.59 GB, the E4B 3.65 GB [1]. `litert-community` pages list several 3 GB-class files (Qwen3.5-2B VL 3.15 GB) [17].
- Qwen3.5-0.8B has many files with confusing names: mixed48 text 487 MB, int8 965 MB, VL 1.30 GB [16]. Only the GGUF Q4_K_M plus F16 projector reaches 738 MB with vision [20].
- Vision projector files are separate and can double the cost of a "1B" model (MiniCPM-V) [23].
- Peak RAM is much higher than file size. Qwen3.5-2B VL on a Galaxy S26 CPU peaked at 2.71 GB [17]; Qwen3-1.7B at 1.11 GB on disk peaked at 2.5 GB RSS on a Fold6 [63]. On a 6 GB phone with Android and other apps, stay well under about 1.5 GB for any model process.
- Android may kill a large background process. Run models in the foreground, in short calls, and release them after use.

**Heat and battery**
- Measured (one phone, one session each): on a Galaxy Z Fold6 (Snapdragon 8 Gen 3) an 8B model reached the severe thermal state in 1 to 2 minutes, big cores fell from 3.1 to about 1.0 GHz, and decode fell from about 6.4 to about 3.5 tok/s; the 4B also reached thermal status 2 [63]. The author's one-line verdict: a 4B model is the practical ceiling for comfortable chat [63]. Small 0.8B bursts of a few seconds should be much gentler (estimate).
- Measured on a OnePlus 13R: image encoding of a large vision model saturated the GPU (screen freezes, 100% GPU) and die temperatures reached 88 to 95 C on CPU paths with a 7B model. A 3B model on GPU stayed near 60 to 72 C [61]. That is a much larger model than the optional tier, but it shows image encoding is the heavy step. Process one photo at a time and never in the background while charging overnight "for all photos".
- No battery measurement exists for the exact models proposed. The only power figures are about 10 W for 7B CPU inference on a flagship [61].

**Other**
- Android developer verification: global rollout from January 2027 covering all installation sources on certified devices; hobby "limited distribution" accounts allow 50 devices with no fee and no government ID; there is an advanced flow for power users to install unregistered apps [73]. Register the Homie package name early.
- `litert-community` is updated daily and files are re-quantised (Qwen3.5-0.8B and 2B were re-quantised on 12 Oct 2026 to fix CPU arithmetic loops, and again later) [16][17]. Pin an exact file by hash and keep it in your own release assets, not "latest".
- Qwen3.5 small models can fall into thinking loops [18]. Force non-thinking mode and cap the output tokens.

---

## 5. Open questions only testing on the two phones can answer

1. What are the two phones' exact chips and RAM, and do they appear on the ML Kit Prompt API list (Gemini Nano)? Run `checkStatus()` on both [30].
2. Real seconds per photo, peak RSS and temperature for Qwen3.5-0.8B VL (GGUF, CPU, 4 threads) on both phones, for a clothes photo and a grocery photo. AI Edge Gallery has an in-app benchmark screen (from 1.0.10, per a secondary source), a quick first test [74].
3. Does the GPU backend work on these phones or run out of memory, as on the Pixel 8a [17]?
4. Is Qwen3.5-0.8B or SigLIP 2 + label list good enough on 50 real photos (kurtas, sarees, steel containers, packets) in the owner's home, compared with ML Kit labels? No Indian household benchmark exists.
5. Do Hindi and Hinglish queries retrieve the right photo with EmbeddingGemma 2 text+vision (388 MB) [48]? Language coverage is not on the cards.
6. SigLIP 2 FP16 on a mid-range CPU: the card measures only a Pixel 8a (about 313 ms CPU on the old path, about 60 ms GPU via CompiledModel) [47]. Does int8 quantisation keep accuracy, and what is the real size?
7. How large is the LiteRT-LM or llama.cpp library inside the APK, and what is the minimum Android level?
8. Does the mother accept an AI-written name at all, or does she prefer voice-only entry? Voice and photo confirm flows matter more than model choice.
9. Is the bundled ML Kit labeller acceptable under "nothing leaves the phone"? Inspect network traffic from the app on a test phone.
10. How many photos fit in the photo budget after resizing, and how does the model download cache behave when storage is nearly full?

---

## 6. Sources

[1] https://developers.google.com/edge/litert-lm/models/gemma-4 : LiteRT-LM Gemma 4 page, sizes (E2B 2.58 GB, E4B 3.65 GB), Apache-2.0, MTP, decode speeds by device.
[2] https://huggingface.co/litert-community/gemma-4-E2B-it-litert-lm : Model card, benchmark table (Galaxy S26 Ultra, Pi 5 etc.), mixed 2/4/8-bit weights, 0.8 GB text weights in memory.
[3] https://huggingface.co/api/models/litert-community/gemma-4-E2B-it-litert-lm?blobs=true : File list with byte sizes (2,588,147,712 standard; per-SoC NPU files), licence tag.
[4] https://github.com/google-ai-edge/LiteRT-LM : Repo README: v0.20.0, Apache-2.0, Kotlin API stable.
[5] https://github.com/google-ai-edge/LiteRT-LM/releases : Release list v0.18.0 to v0.20.0 with dates.
[6] https://developers.google.com/edge/litert-lm/android : Android quick start: dependency, backends, inputs, init time.
[7] https://raw.githubusercontent.com/google-ai-edge/LiteRT-LM/main/LICENSE : LiteRT-LM licence text (Apache-2.0).
[8] https://developers.googleblog.com/en/blazing-fast-on-device-genai-with-litert-lm/ : Google blog, 19 May 2026: MTP, constrained decoding, memory behaviour, NPU on Android.
[9] https://github.com/google-ai-edge/LiteRT : LiteRT repo: Apache-2.0, accelerators and NPU vendors, CompiledModel API.
[10] https://developers.google.com/edge/litert-lm/overview : LiteRT-LM overview: hardware support, model list, no library size.
[11] https://developers.google.com/edge/mediapipe/solutions/genai/llm_inference/android : MediaPipe LLM page now pointing to LiteRT-LM.
[12] https://blog.google/innovation-and-ai/technology/developers-tools/gemma-4/ : Gemma 4 launch post, 2 Apr 2026: Apache 2.0, 140+ languages, E2B/E4B.
[13] https://huggingface.co/google/gemma-4-E2B-it : Gemma 4 E2B card: benchmarks, parameters, image and audio input.
[14] https://huggingface.co/api/models/google/gemma-4-E2B-it : HF metadata: apache-2.0 tag, not gated.
[15] https://huggingface.co/api/models/ggml-org/gemma-4-E2B-it-GGUF?blobs=true : GGUF sizes (Q4_0 2.84 GB, mmproj 0.56 GB).
[16] https://huggingface.co/litert-community/Qwen3.5-0.8B : LiteRT-LM Qwen3.5-0.8B: file sizes, S25 Ultra and Pixel 9 numbers.
[17] https://huggingface.co/litert-community/Qwen3.5-2B : LiteRT-LM Qwen3.5-2B: sizes, Galaxy S26 numbers, Pixel 8a GPU out-of-memory note.
[18] https://huggingface.co/Qwen/Qwen3.5-0.8B : Official card: Apache-2.0, vision and multilingual benchmarks, thinking-loop warning.
[19] https://huggingface.co/Qwen/Qwen3.5-2B : Official card: Apache-2.0, 201 languages, benchmark scores.
[20] https://huggingface.co/api/models/unsloth/Qwen3.5-0.8B-GGUF?blobs=true : GGUF sizes for Qwen3.5-0.8B and projector.
[21] https://huggingface.co/api/models/unsloth/Qwen3.5-2B-GGUF?blobs=true : GGUF sizes for Qwen3.5-2B and projector.
[22] https://huggingface.co/openbmb/MiniCPM-V-4.7-1B : MiniCPM-V 4.7 1B card: Apache-2.0 tag, no language list.
[23] https://huggingface.co/api/models/openbmb/MiniCPM-V-4.7-1B-gguf?blobs=true : GGUF sizes including large F16 projector files.
[24] https://huggingface.co/api/models/HuggingFaceTB/SmolVLM2-500M-Video-Instruct : SmolVLM2-500M metadata: apache-2.0, English.
[25] https://huggingface.co/api/models/ggml-org/SmolVLM2-256M-Video-Instruct-GGUF?blobs=true : SmolVLM2-256M GGUF sizes.
[26] https://huggingface.co/api/models/ggml-org/SmolVLM2-500M-Video-Instruct-GGUF?blobs=true : SmolVLM2-500M GGUF sizes.
[27] https://huggingface.co/api/models/moondream/moondream3-preview : Moondream 3 metadata: license:other, 9.3B parameters, 66 GB.
[28] https://huggingface.co/api/models?author=litert-community&sort=lastModified&limit=60 : litert-community listing with licence tags (LFM "other", Gemma 3 "gemma").
[29] https://developers.google.com/ml-kit/genai : ML Kit GenAI overview: APIs, device support, on-device and offline claims.
[30] https://developers.google.com/ml-kit/genai/prompt/android/get-started : Prompt API: beta, bootloader limit, 10 images, 4,000-token window, quota, download states.
[31] https://developers.google.com/ml-kit/genai/image-description/android : Image Description API: English only, beta.
[32] https://developers.google.com/ml-kit/terms : ML Kit terms: what is and is not sent to Google, metrics, disclosure duty.
[33] https://developers.google.com/ml-kit/android-data-disclosure : ML Kit data disclosure: identifiers and diagnostic data.
[34] https://developer.android.com/blog/posts/ml-kit-s-prompt-api-unlock-custom-on-device-gemini-nano-experiences : Prompt API alpha post, 30 Oct 2025: offline, image use, best on Pixel 10.
[35] https://developer.android.com/blog/posts/announcing-gemma-4-in-the-ai-core-developer-preview : Gemma 4 in AICore developer preview, 2 Apr 2026, Gemini Nano 4, CPU fallback.
[36] https://developers.google.com/ml-kit/genai/speech-recognition/android : ML Kit speech recognition: Hindi beta, API level 31, alpha status.
[37] https://developers.google.com/ml-kit/vision/image-labeling : ML Kit Image Labeling overview: 400+ categories, custom models.
[38] https://developers.google.com/ml-kit/vision/image-labeling/label-map : Default label map (about 430 labels; Shirt and Bottle absent).
[39] https://developers.google.com/ml-kit/vision/image-labeling/android : Gradle artifacts and size impact (5.7 MB bundled, 200 KB via Play services).
[40] https://developers.google.com/ml-kit/vision/text-recognition/v2 : ML Kit text recognition scripts incl. Devanagari.
[41] https://developers.google.com/ml-kit/vision/text-recognition/v2/android : Text recognition artifacts and sizes (about 4 MB per script bundled).
[42] https://developers.google.com/ml-kit/vision/subject-segmentation : Subject segmentation: beta, offline, about 200 ms on a Pixel 7 Pro.
[43] https://developer.android.com/jetpack/androidx/releases/palette : AndroidX Palette 1.1.0 stable, 21 Oct 2026.
[44] https://developers.google.com/edge/mediapipe/solutions/vision/image_classifier : MediaPipe image classifier: EfficientNet-Lite0/2, 1,000 ImageNet classes, Pixel 6 latency.
[45] https://huggingface.co/litert-community/MediaPipe-ImageEmbedder-MobileNet-V3-Small : MobileNetV3-small embedder: 4.1 MB, Apache-2.0, Pixel 6 latency.
[46] https://huggingface.co/api/models/timm/mobilenetv3_large_100.ra_in1k : timm MobileNetV3 metadata: apache-2.0, imagenet-1k.
[47] https://huggingface.co/litert-community/SigLIP2-base-patch16-224 : SigLIP 2 LiteRT FP16 image encoder: 185 MB, Pixel 8a and Galaxy S26 latencies, no text tower.
[48] https://huggingface.co/litert-community/embeddinggemma-2-text-vision-440m-litert-lm : EmbeddingGemma 2 text+vision 440M: 388 MB, device latencies.
[49] https://blog.google/innovation-and-ai/technology/developers-tools/embeddinggemma-2/ : EmbeddingGemma 2 announcement, 6 Oct 2026: Apache-2.0, RAM figures.
[50] research_notes/Homie free tools and Claude skills/embeddings_vector_search.md : Earlier desktop research on CLIP/SigLIP licences and Hindi retrieval (reused).
[51] https://image-net.org/accessagreement : ImageNet terms of access (non-commercial research and education).
[52] https://open-meteo.com/en/terms : Open-Meteo terms: non-commercial free use, limits, CC BY 4.0, IP and coordinate logs for 90 days.
[53] https://open-meteo.com/en/features#terms : Open-Meteo: no key needed for non-commercial use.
[54] https://aistudio.google.com/docs/terms : Gemini API terms: free-tier training and human review, 18+, EEA/UK/CH paid only.
[55] https://aistudio.google.com/docs/rate-limits : Gemini rate limits page (per project, partial model list).
[56] https://aistudio.google.com/docs/pricing : Gemini pricing page: free-tier models and "used to improve our products: Yes"; 2.5 Flash/Pro reroute on 1 Dec 2026.
[57] https://aistudio.google.com/docs/available-regions : Gemini API available regions (India listed).
[58] https://openrouter.ai/blog/tutorials/free-llm-apis-compared/ : Secondary roundup of free LLM API tiers (not verified against providers).
[59] https://dev.to/tariqnasser/free-llm-api-tiers-in-october-2026-whats-left-and-how-i-chain-them-227l : Secondary roundup, Oct 2026.
[60] https://arxiv.org/html/2604.24636 : Independent paper: Gemma 4 E2B on Pixel 7 Pro, about 400 prefill and 30 decode tok/s on CPU.
[61] https://arxiv.org/html/2507.08505v2 : OnePlus 13R study: image encoding time, temperatures, power for llama.cpp and MLC vision models.
[62] https://github.com/sanatani-hackers/Llama.cpp-termux : Self-reported llama.cpp numbers on Snapdragon 7 Gen 3, Dimensity 8350, Snapdragon 870 and Helio P35.
[63] https://github.com/RomanQuintero/pocket-llama : Self-reported Qwen3 ladder on Galaxy Z Fold6 with thermal throttling data.
[64] https://github.com/ggml-org/llama.cpp/releases : llama.cpp releases: b12858 on 30 Nov, Android arm64 builds.
[65] https://github.com/ggml-org/llama.cpp/blob/master/docs/backend/snapdragon/README.md : llama.cpp Snapdragon (Adreno and Hexagon) backend notes.
[66] https://raw.githubusercontent.com/ggml-org/llama.cpp/master/docs/android.md : llama.cpp Android guide.
[67] https://raw.githubusercontent.com/ggml-org/llama.cpp/master/LICENSE : llama.cpp MIT licence.
[68] https://github.com/mlc-ai/mlc-llm : MLC LLM repo: Apache-2.0, Android via OpenCL.
[69] https://github.com/mlc-ai/mlc-llm/releases : MLC LLM releases page (pre-release only).
[70] https://github.com/pytorch/executorch/releases : ExecuTorch v1.6.0, 12 Nov 2026.
[71] https://raw.githubusercontent.com/pytorch/executorch/main/LICENSE : ExecuTorch BSD licence.
[72] https://learn.arm.com/learning-paths/smartphones-and-mobile/build-android-chat-app-using-onnxruntime/3-build-onnxruntime-generate-api : ONNX Runtime GenAI Android build path (from search results; release dates from a package index listing).
[73] https://developer.android.com/blog/posts/android-developer-verification-2027 : Android developer verification rollout, limited distribution accounts (50 devices).
[74] https://dev.to/samdude/gemma-4-on-android-tricks-for-faster-on-device-inference-3kj5 : Unsourced "2 to 5 tok/s on mid-range" claim (not measured).
[75] research_notes/Homie free tools and Claude skills/local_llms_ollama.md : Earlier research on model licences (Phi-4-mini, Granite, Gemma 3/3n, LFM, Moondream 2), Hindi support and Hinglish gaps (reused).
[76] https://www.mintlify.com/alichherawalla/off-grid-mobile-ai/technical/performance-benchmarks : Third-party app docs quoted in search results for SmolVLM image times; the page itself returned HTTP 410 when fetched, so these figures are unverified.
[77] https://arxiv.org/pdf/2611.09085 : Preprint on romanised Indic generation (seen only as a search-result summary; not opened).
[78] https://arxiv.org/abs/2504.05299 : SmolVLM paper: 256M model uses under 1 GB GPU memory (vendor-claimed, GPU not phone).
