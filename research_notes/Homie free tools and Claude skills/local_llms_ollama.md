# Local vision-language models and small text LLMs through Ollama / llama.cpp (state on 30 November 2026)

Method: every Ollama library, Ollama docs, GitHub and Hugging Face fact below was fetched live on 30 Nov 2026. "Ollama manifest" means the per-tag page on ollama.com (it shows architecture, parameter count, quantisation, file sizes and the licence blob). Hugging Face (HF) "created" dates are repository creation dates, which can precede the public release. Anything not confirmed in a primary source is marked UNVERIFIED.

## 1. Which vision models are in the Ollama library today and suit item tagging?

### Takeaway
The Ollama library lists 50 locally runnable vision models, but only three small, permissively licensed ones are realistic for 8-16 GB CPU-only machines: `qwen3.5:4b` (3.3 GB), `gemma4:e2b` (4.6 GB) and `minicpm-v4.6:1b` (1.6 GB), all Apache-2.0. The older staples (LLaVA, the Moondream 2 snapshot, Llama 3.2 Vision, Qwen2.5-VL, Gemma 3/3n) are stale, cost more per image, or carry custom licences, and SmolVLM, Moondream 3, Phi vision and the newer Granite Vision models are not in the official library at all.

### Cited Findings

#### What the library contains
- The library's "vision + local" filter returns 50 models. The small ones relevant here are `qwen3.5`, `qwen3-vl`, `qwen2.5vl`, `gemma4`, `gemma3`, `gemma3n`, `minicpm-v`, `minicpm-v4.5`, `minicpm-v4.6`, `moondream`, `llama3.2-vision`, `llava`, `llava-phi3`, `llava-llama3`, `bakllava`, `granite3.2-vision`, `lfm3-vl`, `lfm3-omni`, `bonsai-2`, `nemotron-3.5-bolt` and `ministral-3`. — [Ollama search, vision + local, newest first](https://ollama.com/search?c=vision&c=local&o=newest)
- New in 2026: Qwen3.5 (HF repos created 27-28 Feb 2026), Gemma 4 (added in Ollama v0.20.0 on 2 Apr 2026 as E2B, E4B, 26B, 31B; the 12B HF repo was created 23 May 2026), MiniCPM-V 4.6 (HF 13 Apr 2026), Bonsai 2 (HF 23 Sep 2026), and LFM3 / LFM3-VL (HF 19-23 Oct 2026, added in Ollama v0.40.12 on 27 Oct 2026). — [Qwen3.5-4B on HF](https://huggingface.co/Qwen/Qwen3.5-4B); [Ollama releases](https://github.com/ollama/ollama/releases); [gemma-4-12B-it on HF](https://huggingface.co/google/gemma-4-12B-it); [MiniCPM-V-4.6 on HF](https://huggingface.co/openbmb/MiniCPM-V-4.6); [Ternary-Bonsai-2-2B-gguf on HF](https://huggingface.co/prism-ml/Ternary-Bonsai-2-2B-gguf); [LFM3-VL-2B on HF](https://huggingface.co/LiquidAI/LFM3-VL-2B)
- Newer tags (Qwen3.5, Gemma 4, LFM3) ship two builds under one tag, an MLX build and a llama.cpp (GGUF) build, which is why the library shows a size range such as "4.6GB - 7.5GB". Since v0.40.0 (25 Sep 2026) Apple Silicon runs the MLX build by default. — [gemma4:e2b manifest](https://ollama.com/library/gemma4:e2b); [Ollama releases](https://github.com/ollama/ollama/releases)
- Not in the official library (each URL returned HTTP 404 on 30 Nov 2026, and a library search for "smolvlm" returned nothing): [smolvlm](https://ollama.com/library/smolvlm), [moondream3](https://ollama.com/library/moondream3), [phi4-multimodal](https://ollama.com/library/phi4-multimodal), [smollm3](https://ollama.com/library/smollm3). The library's Phi entries are text-only apart from the community LLaVA fine-tune `llava-phi3`. — [Ollama search "phi"](https://ollama.com/search?q=phi)

#### Realistic candidates (fit in 8-16 GB RAM)

| Ollama tag | Parameters (LLM + vision projector) | Download | Weights licence | Source |
|---|---|---|---|---|
| `qwen3.5:4b` | 4.21B Q4_K_M (2.6 GB) + 334M projector (676 MB) | 3.3 GB (GGUF); 4.0 GB (MLX) | Apache-2.0 | [manifest](https://ollama.com/library/qwen3.5:4b); [HF](https://huggingface.co/Qwen/Qwen3.5-4B) |
| `qwen3.5:2b` | 1.88B Q8_0 (2.0 GB) + 331M projector (671 MB) | 2.7 GB; `qwen3.5:2b-q4_K_M` is 1.9 GB | Apache-2.0 | [manifest](https://ollama.com/library/qwen3.5:2b); [tags](https://ollama.com/library/qwen3.5/tags) |
| `qwen3.5:0.8b` | 752M Q8_0 (812 MB) + 101M projector (207 MB) | 1.3 GB | Apache-2.0 | [manifest](https://ollama.com/library/qwen3.5:0.8b) |
| `qwen3.5:9b` | 8.95B Q4_K_M (5.6 GB) + 456M projector (922 MB) | 6.6 GB | Apache-2.0 | [manifest](https://ollama.com/library/qwen3.5:9b) |
| `gemma4:e2b` | 4.65B in the GGUF (card: 2.3B effective, 5.1B with embeddings), Q4_K_M 3.5 GB + 476M projector (987 MB) | 4.6 GB (GGUF); 7.5 GB (MLX) | Apache-2.0 | [manifest](https://ollama.com/library/gemma4:e2b); [HF](https://huggingface.co/google/gemma-4-E2B-it) |
| `gemma4:e4b` (= `gemma4:latest`) | 7.52B in the GGUF (card: 4.5B effective, 8B with embeddings), 5.5 GB + 478M projector (992 MB) | 6.6 GB (GGUF); 9.5 GB (MLX) | Apache-2.0 | [manifest](https://ollama.com/library/gemma4:e4b); [library page](https://ollama.com/library/gemma4) |
| `minicpm-v4.6:1b` | 752M Q4_K_M (529 MB) + 548M projector F16 (1.1 GB); built on SigLIP2-400M + Qwen3.5-0.8B | 1.6 GB | Apache-2.0 on HF (no licence blob in the Ollama manifest) | [manifest](https://ollama.com/library/minicpm-v4.6:1b); [HF](https://huggingface.co/openbmb/MiniCPM-V-4.6) |
| `qwen3-vl:2b-instruct` / `4b-instruct` / `8b-instruct` | 2.13B / 4.02B + 415M projector / 8.19B + 576M projector | 1.9 GB / 3.3 GB / 6.2 GB | Apache-2.0 | [tags](https://ollama.com/library/qwen3-vl/tags); [HF 4B](https://huggingface.co/Qwen/Qwen3-VL-4B-Instruct) |
| `minicpm-v4.5:8b` | 8.19B Q4_K_M (5.0 GB) + 527M projector (1.1 GB) | 6.1 GB | Apache-2.0 on HF | [manifest](https://ollama.com/library/minicpm-v4.5:8b); [HF](https://huggingface.co/openbmb/MiniCPM-V-4_5) |
| `bonsai-2:2b` / `4b` / `9b` | Ternary-weight quantisations of Qwen3.5-2B / 4B / 9B (1.88B / 4.21B LLM + ~331-334M projector) | 911 MB / 1.6 GB / 3.2 GB | Apache-2.0 | [manifest 2b](https://ollama.com/library/bonsai-2:2b); [HF](https://huggingface.co/prism-ml/Ternary-Bonsai-2-2B-gguf) |
| `lfm3-vl:2b` | 1.73B Q4_K_M (1.1 GB) + 189M projector (379 MB); card says 1.92B total | 1.5 GB (GGUF); 1.7 GB (MLX) | LFM Open License v1.0 (custom, see below) | [manifest](https://ollama.com/library/lfm3-vl:2b); [library page](https://ollama.com/library/lfm3-vl) |

- Remaining Qwen3-VL sizes: `qwen3-vl:8b` (= `latest`) 6.2 GB, `30b` 20 GB, `32b` 21 GB, `235b` 143 GB. `qwen3-vl:235b-cloud` is a cloud tag, not a download. Qwen3-VL needs Ollama 0.12.7 or later. The bare `qwen3-vl:2b`, `4b` and `8b` tags share digests with the `-thinking` builds; the `-instruct` tags are separate builds. — [qwen3-vl tags](https://ollama.com/library/qwen3-vl/tags); [qwen3-vl page](https://ollama.com/library/qwen3-vl)
- `gemma4:12b` is 8.0 GB (11.9B Q4_K_M 7.4 GB + 52.4M projector), `26b` 16-19 GB, `31b` 19-20 GB; `gemma4:cloud` and `gemma4:31b-cloud` are cloud tags. — [gemma4 tags](https://ollama.com/library/gemma4/tags)
- MiniCPM-V's latest release is 4.7 (HF, 6 Oct 2026, Apache-2.0, 1B and 35B-A3B variants). It is not in the official library; it exists under the publisher namespace as `openbmb/minicpm-v4.7:1b` (1.8 GB). — [MiniCPM-V-4.7-1B on HF](https://huggingface.co/openbmb/MiniCPM-V-4.7-1B); [openbmb/minicpm-v4.7 tags](https://ollama.com/openbmb/minicpm-v4.7/tags)

#### In the library but poor fits

| Ollama tag | Parameters | Download | Weights licence | Why it is a poor fit | Source |
|---|---|---|---|---|---|
| `gemma3:4b` | 3.88B Q4_K_M (2.5 GB) + 420M projector (851 MB) | 3.4 GB | Gemma Terms of Use (custom) | Custom licence; superseded by Apache-2.0 Gemma 4 | [manifest](https://ollama.com/library/gemma3:4b) |
| `gemma3n:e2b` / `e4b` | 4.46B (5.7 GB) / 6.87B (7.6 GB), each + 983M F16 projector (2.1 GB) | 7.8 GB / 9.8 GB | Gemma Terms of Use (custom) | Large downloads; custom licence | [manifest e2b](https://ollama.com/library/gemma3n:e2b); [manifest e4b](https://ollama.com/library/gemma3n:e4b) |
| `moondream:1.8b` (= `v2`) | 1.42B phi2 Q4_0 (829 MB) + 454M projector (910 MB) | 1.7 GB | Apache-2.0 | 2K context; library entry last updated "2 years ago" | [manifest](https://ollama.com/library/moondream:1.8b); [tags](https://ollama.com/library/moondream/tags) |
| `llama3.2-vision:11b` | 10.7B Q4_K_M | 7.8 GB (`90b` is 55 GB) | Llama 3.2 Community License + Acceptable Use Policy (custom) | Too big for 8 GB; licence; see notes | [manifest](https://ollama.com/library/llama3.2-vision:11b) |
| `llava:7b` (v1.6) / `13b` / `34b` | 7.24B Q4_0 (4.1 GB) + 312M projector | 4.7 / 8.0 / 20 GB | Apache-2.0 blob on `llava:7b` | Updated "2 years ago" | [manifest](https://ollama.com/library/llava:7b); [tags](https://ollama.com/library/llava/tags) |
| `llava-phi3:3.8b` | 3.82B + 303M projector | 2.9 GB | None stated in the manifest or on HF | Licence unclear; 2024 model | [manifest](https://ollama.com/library/llava-phi3:3.8b); [HF](https://huggingface.co/xtuner/llava-phi-3-mini) |
| `llava-llama3:8b` | 8.03B + 312M projector | 5.5 GB | None stated in the manifest or on HF | Licence unclear; 2024 model | [manifest](https://ollama.com/library/llava-llama3:8b); [HF](https://huggingface.co/xtuner/llava-llama-3-8b-v1_1) |
| `bakllava:7b` | 7.24B + 312M projector | 4.7 GB | Apache-2.0 on HF | 2023 model | [manifest](https://ollama.com/library/bakllava:7b); [HF](https://huggingface.co/SkunkworksAI/BakLLaVA-1) |
| `qwen2.5vl:3b` / `7b` | 3.75B / 8.29B Q4_K_M | 3.2 GB / 6.0 GB | 7B: Apache-2.0. 3B: licence conflict (below) | Licence conflict; weak labeller; heavy image token cost | [manifest 3b](https://ollama.com/library/qwen2.5vl:3b); [manifest 7b](https://ollama.com/library/qwen2.5vl:7b) |
| `minicpm-v:8b` (v2.6) | 7.61B Q4_0 (4.4 GB) + 504M projector | 5.5 GB | OpenBMB custom licence ("Version 1.0, June 5, 2024 (c) 2024 OpenBMB. All rights reserved") | Custom licence; superseded | [manifest](https://ollama.com/library/minicpm-v:8b) |
| `granite3.2-vision:2b` | 2.53B Q4_K_M (1.5 GB) + 442M projector (893 MB) | 2.4 GB | Apache-2.0 on HF | Built for documents, tables and charts | [manifest](https://ollama.com/library/granite3.2-vision:2b); [HF](https://huggingface.co/ibm-granite/granite-vision-3.2-2b) |
| `nemotron-3.5-bolt:e4b` | 7.52B (Gemma 4 architecture) + 478M projector | 7.9 GB | OpenMDW-1.1 (custom) | Size and licence | [manifest](https://ollama.com/library/nemotron-3.5-bolt:e4b) |
| `ministral-3:3b` | 3.85B Q4_K_M | 3.0 GB | Apache-2.0 | No Hindi in its 11 listed languages | [manifest](https://ollama.com/library/ministral-3:3b); [HF](https://huggingface.co/mistralai/Ministral-3-3B-Instruct-2512) |

#### Licence flags
- Gemma 4 is Apache-2.0 on HF and in the Ollama licence blob. Gemma 3, 3n and FunctionGemma remain under the Gemma Terms of Use (last modified 1 Apr 2026), which permit redistribution only if you pass on the use restrictions, give recipients a copy of the agreement and include a notice file; they incorporate a Prohibited Use Policy, and Google may terminate for breach. — [gemma-4-E2B-it on HF](https://huggingface.co/google/gemma-4-E2B-it); [Gemma Terms of Use](https://gemma.ai/resources/terms/)
- LICENCE CONFLICT: Qwen2.5-VL-3B is under the "Qwen RESEARCH LICENSE AGREEMENT" on HF ("FOR NON-COMMERCIAL PURPOSES ONLY"; commercial users "shall request a license"), while the Ollama `qwen2.5vl:3b` manifest shows an Apache-2.0 blob. Qwen2.5-VL-7B is Apache-2.0 on HF. — [Qwen2.5-VL-3B LICENSE](https://huggingface.co/Qwen/Qwen2.5-VL-3B-Instruct/blob/main/LICENSE); [qwen2.5vl:3b manifest](https://ollama.com/library/qwen2.5vl:3b); [Qwen2.5-VL-7B on HF](https://huggingface.co/Qwen/Qwen2.5-VL-7B-Instruct)
- LFM Open License v1.0 (LFM3, LFM3-VL, LFM2.5) is a custom licence: commercial-use rights are "conditioned upon You or Your Legal Entity not exceeding the Threshold", defined as annual revenue of USD 10 million or more. — [LFM3-VL-2B LICENSE](https://huggingface.co/LiquidAI/LFM3-VL-2B/blob/main/LICENSE)
- Llama 3.2 Vision is under the custom Llama 3.2 Community License. Its card says licence rights "are not being granted" to individuals domiciled in, or companies with a principal place of business in, the EU (end users of products are exempt), and that for image+text use "English is the only language supported". — [Llama-3.2-11B-Vision-Instruct on HF](https://huggingface.co/meta-llama/Llama-3.2-11B-Vision-Instruct)
- Ollama v0.30.0 (13 May 2026) lists "llama3.2-vision is not yet supported" as a known issue of its llama.cpp-based engine; no later release note mentions a fix. — [Ollama releases](https://github.com/ollama/ollama/releases)
- Moondream 3 (Preview) is a 9B mixture-of-experts model (2B active) under Business Source License 1.1 with an additional use grant; its own summary says a consumer photo app that auto-tags images is allowed. Moondream 3.1 (9B-A2B, HF 30 Jun 2026) uses a custom "moondream-model-license-1.0". Moondream 2 is Apache-2.0; its latest HF release is 2025-06-21 and the card calls it the "previous generation". — [Moondream 3 LICENSE](https://huggingface.co/moondream/moondream3-preview/blob/main/LICENSE.md); [moondream3-preview card](https://huggingface.co/moondream/moondream3-preview); [moondream3.1-9B-A2B](https://huggingface.co/moondream/moondream3.1-9B-A2B); [moondream2](https://huggingface.co/vikhyatk/moondream2)

#### Models that exist only outside the official library
- SmolVLM (256M, 500M, 2.2B) and SmolVLM2 are Apache-2.0 and English-only on HF; llama.cpp publishes ready GGUFs for them (`ggml-org/SmolVLM2-2.2B-Instruct-GGUF` and others). — [SmolVLM2-2.2B-Instruct](https://huggingface.co/HuggingFaceTB/SmolVLM2-2.2B-Instruct); [llama.cpp multimodal docs](https://github.com/ggml-org/llama.cpp/blob/master/docs/multimodal.md)
- Phi-3.5-vision and Phi-4-multimodal are MIT on HF; neither is in the Ollama library. — [Phi-3.5-vision-instruct](https://huggingface.co/microsoft/Phi-3.5-vision-instruct); [Phi-4-multimodal-instruct](https://huggingface.co/microsoft/Phi-4-multimodal-instruct)
- Newer Granite vision models on HF, all Apache-2.0 and not in the Ollama library: granite-vision-3.3-2b (Jun 2025), granite-4.0-3b-vision (Mar 2026), granite-vision-4.1-4b (Apr 2026). — [granite-vision-4.1-4b](https://huggingface.co/ibm-granite/granite-vision-4.1-4b); [Ollama search "granite"](https://ollama.com/search?q=granite)

#### How good they are at everyday objects
- The most relevant independent test is PhotoPrism's (run dated 8 Aug 2026; Ollama 0.32.6; 16 images at 720 px, several "deliberately adversarial"; RTX 4060 8 GB). "Coverage" is the share of images where the labels named both the main subject and its setting. — [PhotoPrism vision model comparison](https://docs.photoprism.app/developer-guide/vision/model-comparison/)

| Model | Labels per image | Multi-word labels | Coverage (built-in prompt) | Coverage (prompt asks for a label count) |
|---|---|---|---|---|
| `qwen3.5:4b` | 3.6 | 1.7% | 88% | 91% |
| `gemma4:latest` (e4b) | 2.9 | 0.0% | 84% | 88% |
| `minicpm-v4.5:8b` | 3.4 | 5.6% | 84% | 94% |
| `gemma4:e2b` | 4.4 | 0.0% | 81% | 91% |
| `gemma3:4b` | 4.1 | 0.0% | 81% | 91% |
| `minicpm-v4.6:1b` | 3.3 | 18.9% | 78% | not tested |
| `qwen3-vl:4b-instruct` | 3.0 | 0.0% | 75% | 97% |
| `qwen3-vl:8b-instruct` | 3.1 | 2.0% | 75% | 97% |
| `qwen3.5:9b` | 1.9 | 6.7% | 69% | not tested |
| `qwen2.5vl:7b` | 1.4 | 0.0% | 56% | not tested |
| `qwen3.5:2b` | 1.2 | 5.0% | 47% | not tested |

- The same source reports that both Gemma 4 variants labelled a cheetah as a leopard on every run, captioned penguins as seals and read a ski jumper as a snowboarder ("guesses confidently instead of staying general"), and it warns that coverage "cannot detect a confidently wrong extra label". — [PhotoPrism Ollama models guide](https://docs.photoprism.app/user-guide/ai/ollama-models/); [PhotoPrism comparison](https://docs.photoprism.app/developer-guide/vision/model-comparison/)
- PhotoPrism describes Gemma 4 as giving "Light, reliable JSON output", and says Qwen-family models "over-generate and truncate the JSON response" unless the prompt caps the output (for example "AT MOST 3 labels"). — [PhotoPrism Ollama models guide](https://docs.photoprism.app/user-guide/ai/ollama-models/)
- Vendor benchmarks (Qwen's own cards; Qwen3.5 scores are thinking / non-thinking): — [Qwen3.5-2B card](https://huggingface.co/Qwen/Qwen3.5-2B); [Qwen3.5-4B card](https://huggingface.co/Qwen/Qwen3.5-4B)

| Benchmark | Qwen3.5-9B | Qwen3.5-4B | Qwen3.5-2B | Qwen3.5-0.8B | Qwen3-VL-4B | Qwen3-VL-2B |
|---|---|---|---|---|---|---|
| RealWorldQA | 80.3 | 79.5 | 74.5 / 71.2 | 63.4 / 61.6 | 73.2 | 69.5 |
| MMBench EN-DEV v1.1 | 90.1 | 89.4 | 83.3 / 81.3 | 69.9 / 68.0 | 86.7 | 81.9 |
| HallusionBench | 69.3 | 65.0 | 58.0 / 51.3 | 53.1 / 46.7 | 64.1 | 54.9 |
| CountBench | 97.2 | 96.3 | 91.4 / 86.8 | 77.0 / 68.6 | 89.4 | 84.1 |

- A cross-vendor table published by Liquid AI (a competitor to the other vendors listed, so treat as vendor-reported): — [LFM3-VL-2B card](https://huggingface.co/LiquidAI/LFM3-VL-2B)

| Benchmark | LFM3-VL-2B | MiniCPM-V 4.7 1B | Qwen3.5-2B | Qwen3.5-4B | Gemma 4 E2B | Gemma 4 12B |
|---|---|---|---|---|---|---|
| MMBench (dev EN v1.1) | 86.1 | 83.4 | 80.0 | 86.5 | 70.9 | 88.2 |
| RealWorldQA | 79.3 | 68.2 | 75.7 | 81.0 | 61.2 | 76.9 |
| CountBenchQA | 93.0 | 86.4 | 87.1 | 92.6 | 78.2 | 95.9 |
| POPE (object hallucination, F1) | 88.7 | 89.2 | 88.1 | 88.1 | 84.2 | 87.6 |
| RefCOCO average (grounding) | 90.5 | 86.3 | 78.3 | 87.4 | 68.0 | 82.2 |

- Google's Gemma 3 card gives the 4B pre-trained model CountBenchQA 26.1, TallyQA 42.5 and RealWorldQA 45.5; images are normalised to 896 x 896 and encoded to 256 tokens each. — [Gemma 3 model card](https://gemma.ai/models/gemma-3/)
- Gemma 4 lets the caller choose a visual token budget of 70, 140, 280, 560 or 1120 tokens per image; the card recommends lower budgets for classification and captioning, higher for small text, and placing the image before the text in the prompt. Its edge models also take audio (30 s maximum). — [Ollama gemma4 page](https://ollama.com/library/gemma4); [gemma-4-E2B-it card](https://huggingface.co/google/gemma-4-E2B-it)
- Qwen3-VL's page claims recognition of "a much wider range of objects" including products, landmarks, animals and plants, and OCR in 32 languages. — [Ollama qwen3-vl page](https://ollama.com/library/qwen3-vl)
- MiniCPM-V 4.6's card says it beats Qwen3.5-0.8B on most vision-language tasks and reaches Qwen3.5-2B level on several benchmarks including HallusionBench and OCRBench. — [MiniCPM-V-4.6 card](https://huggingface.co/openbmb/MiniCPM-V-4.6)
- A Raspberry Pi 5 hands-on with Moondream 2 (2B and 0.5B) reports a mustard jar confused with a juice box, a car model misidentified with confident output, and unreliable answers to multi-part questions. — [Core Electronics Moondream guide](https://core-electronics.com.au/guides/raspberry-pi/getting-started-with-moondream-on-the-pi-5-human-like-computer-vision/)

### Inferences
- For single-item tagging (name, category, colour, tags), `qwen3.5:4b` and `gemma4:e2b` are the two serious choices. The independent 16-image test cannot separate them (one image is about 6 percentage points), while the vendor benchmarks favour Qwen3.5-4B clearly on perception, counting and grounding. Gemma 4 E2B's advantages are cleaner JSON and the cheapest image encoding (see question 2).
- RAM guide (estimate, not published by Ollama): plan for the GGUF download size plus roughly 1-2 GB at a 4K context. That puts `minicpm-v4.6:1b` near 2.5-3 GB, `qwen3.5:4b` near 4.5-5.5 GB and `gemma4:e2b` near 5.5-6.5 GB. Measured points appear under question 2.
- `gemma3n` no longer makes sense in Ollama: its tags grew to 7.8-9.8 GB, while Gemma 4 E2B is smaller, newer and Apache-2.0.
- `bonsai-2` (ternary Qwen3.5 at about half the Q4 size) is the most interesting unproven option for an 8 GB Pi, because it keeps Qwen3.5's architecture and Apache-2.0 licence at 0.9-1.6 GB.

### Gaps
- UNVERIFIED: per-model RAM/VRAM requirements. Ollama publishes none; only scattered third-party measurements exist.
- UNVERIFIED: whether `llama3.2-vision` works in Ollama v0.40.19 (flagged unsupported in v0.30.0, no later note found).
- UNVERIFIED: whether Moondream 3 / 3.1 or Phi-4-multimodal run under llama.cpp or Ollama at all. llama.cpp's docs list only "Moondream2 20250414".
- UNVERIFIED: Bonsai 2's quality and CPU speed. The only claim is the vendor's "close to full-precision quality"; the Ollama manifest shows its quantisation as "(!unknown_file_type 41!)".
- UNVERIFIED: which build (MLX or llama.cpp) a plain `ollama pull` selects on Linux x86 and ARM. The release notes only state the Apple Silicon default.
- No benchmark was found that tests these models on household items specifically (clothes, groceries, gadgets, documents); every quality figure above comes from general-purpose image sets.

## 2. How fast is each realistic candidate on a CPU-only laptop and on a Raspberry Pi 5?

### Takeaway
No source publishes seconds-per-image for Qwen3.5, Gemma 4 or MiniCPM-V 4.6 on a Pi 5 or an ordinary CPU-only laptop. The evidence that exists says CPU-only vision is a 10-second-to-minutes job per photo (versus 1-3 s on an 8 GB GPU), and that small text models run at about 10 tokens/s on a Pi 5 (1B class) and 4-5 tokens/s (3-4B class).

### Cited Findings

#### Image token cost (drives CPU prefill time)
- Prompt tokens for one 720 px image (caption prompt / labels prompt), measured on Ollama 0.32.6 with a 4096-token context; the source calls it a 5.7x spread for identical input and "a property of the model's vision encoder, not of the thumbnail": — [PhotoPrism comparison](https://docs.photoprism.app/developer-guide/vision/model-comparison/)

| Model family | Prompt tokens (caption / labels) |
|---|---|
| `gemma4:e2b`, `gemma4:latest` | 208 / 284 |
| `minicpm-v4.5:8b`, `minicpm-v4.6:1b` | 248-256 / 318-332 |
| `gemma3:4b` | 318-319 / 390-396 |
| `qwen3.5:2b` / `4b` / `9b` | 408 / 486 |
| `qwen2.5vl:7b`, `qwen3-vl:*` | 1112-1123 / 1182 |

#### With a modest GPU
- RTX 4060 8 GB, median seconds per image (caption / labels): `minicpm-v4.6:1b` 0.6 / 0.8; `gemma4:e2b` 0.7 / 2.2; `gemma4:e4b` 0.8 / 2.6; `qwen3.5:4b` 0.9 / 2.5; `qwen3-vl:4b-instruct` 1.2 / 2.4; `gemma3:4b` 1.4 / 3.0; `qwen3.5:2b` labels 0.8; `qwen3-vl:8b-instruct` labels 5.2. — [PhotoPrism comparison](https://docs.photoprism.app/developer-guide/vision/model-comparison/)
- The thinking build `qwen3-vl:4b` took 6.4-6.6 s and about 414 output tokens for a twelve-word caption, against 1.2 s and 24 tokens for `qwen3-vl:4b-instruct`. — [PhotoPrism Ollama models guide](https://docs.photoprism.app/user-guide/ai/ollama-models/)
- GTX 1650 Ti Mobile 4 GB with a Ryzen 5 4600H (Ollama 0.23.1, `gemma4:e2b`): CPU-only 17 tokens/s and 5,390 ms average total latency for about 60 output tokens; with 35 of 36 layers on the GPU, 39 tokens/s and 2,174 ms (2.3-2.5x). — [dev.to, 4 GB mobile GPU test](https://dev.to/mrviduus/i-put-ollama-on-a-4-gb-mobile-gpu-and-got-25-heres-the-vram-math-3mhk)
- `gemma3:4b` over 20 images (Ollama v0.15.4, Feb 2026): RTX 2060 Super 8 GB 58.81 s total; Radeon 890M integrated GPU 809.83 s; Ryzen AI 9 HX 370 CPU-only 1,795.95 s. That is about 2.9, 40 and 90 s per image. — [dev.to, HX 370 vs 2060 Super](https://dev.to/koyogi/cruel-ai-marketing-why-the-latest-hx-370-is-still-no-match-for-a-5-year-old-2060-super-5164)
- Ollama supports NVIDIA GPUs with compute capability 5.0+ (driver 550 or newer) and AMD GPUs via ROCm; additional GPU support on Windows and Linux comes through Vulkan, "enabled by default when the backend is installed". — [Ollama hardware support](https://docs.ollama.com/gpu)

#### CPU-only laptops and desktops
- PhotoPrism's guidance: "Without GPU acceleration, Ollama models will be significantly slower, taking anywhere from 10 seconds to over a minute to complete"; machines without a GPU penalise heavy vision encoders such as Qwen3-VL more than lighter ones such as Gemma 4. — [PhotoPrism Ollama models guide](https://docs.photoprism.app/user-guide/ai/ollama-models/)
- An earlier PhotoPrism caption study measured 24-36 s per image for Qwen2.5-VL and Gemma 3 on an AMD Ryzen AI 9 365 CPU. — [PhotoPrism comparison](https://docs.photoprism.app/developer-guide/vision/model-comparison/)
- User report: `gemma4:e2b` on a 2016 Intel i7 HP EliteBook with 16 GB RAM and no GPU (Ollama 0.23.3) took "about 8 minutes" for an image test, and 30-60 s for a code answer. — [dev.to, 10-year-old laptop](https://dev.to/tech_girlll/i-ran-googles-gemma-4-on-a-10-year-old-laptop-with-no-gpu-here-is-what-i-found-56b2)
- Text generation, older Intel i5 laptop with about 12 GB RAM, CPU-only, Ollama (15 May 2026): `qwen3:0.6b` ~34-36 tokens/s; `gemma3:1b` ~18.6; `gemma4:e2b` ~9.9; `granite4:3b` ~8.5-9; Phi-4-mini 6.90 (prompt processing 20.06 tokens/s); `ministral-3:8b` ~3.16. — [It's FOSS, LLMs without a GPU](https://itsfoss.com/testing-local-llms-without-gpu)
- Intel i5-6400 desktop, 24 GB RAM, Ollama 0.23.2 (a 2 GB GTX 950 took a partial offload): `gemma4:e2b` 6.5-6.9 tokens/s using 6.3 GB RAM on average (6.9 GB peak); `gemma4:e4b` 5.0 tokens/s using 8.9 GB (9.8 GB peak). These were the earlier 7.2 GB and 9.6 GB builds. — [dev.to, 2015 desktop benchmark](https://dev.to/gramli/old-pc-vs-new-ai-can-a-2015-desktop-actually-run-gemma-4-2b-vs-4b-benchmark-2eg6)

#### Raspberry Pi 5 (4x Cortex-A76, CPU only)

| Model | Runtime | Generation tokens/s | Other | Source |
|---|---|---|---|---|
| `gemma3:1b` Q4_K_M | Ollama, 8192 context | 11.53 | 1,394 MB RAM | [Stratosphere Pi 5 study](https://stratospherelinuxips.readthedocs.io/en/develop/immune/research_rpi_llm_performance.html) |
| `llama3.2:1b` Q4_K_M | Ollama | 11.22 | 2,416 MB RAM | same |
| `qwen2.5:1.5b` | Ollama | 9.97 | 1,849 MB RAM | same |
| `smollm2:1.7b` | Ollama | 8.23 | 5,318 MB RAM | same |
| `qwen2.5:3b` | Ollama | 5.2 | 3,026 MB RAM | same |
| `llama3.2:3b` | Ollama | 4.69 | 4,659 MB RAM | same |
| Gemma 3 270M | Ollama, Pi 5 8 GB | ~22 | ~45 prompt tokens/s | [Gemma 3 on Pi 5 benchmark](https://www.kunalganglani.com/blog/gemma-3-raspberry-pi-5-benchmark.md) |
| Gemma 3 1B Q4_K_M | Ollama | ~10 | ~25 prompt tokens/s, ~1.1 GB RAM | same |
| Gemma 3 4B Q4_K_M | Ollama | ~3.5 | ~8 prompt tokens/s, ~3.8 GB RAM | same |
| Gemma 3 4B QAT | Ollama | ~5 | ~12 prompt tokens/s, ~2.8 GB RAM | same |
| Gemma 3n E2B / E4B | Ollama | ~6 / ~2.5 | ~14 / ~6 prompt tokens/s | same |
| Llama 3.2 1B / Gemma 3 1B / Qwen2.5 1.5B, Q4_K_M | llama.cpp, Pi 5 16 GB | 9.3 / 10.1 / 7.9 | first token 0.6-0.7 s | [SpecPicks Pi 5 llama.cpp](https://specpicks.com/reviews/raspberry-pi-5-local-llm-llama-cpp-tokens-per-second-2026) |
| Llama 3.2 3B / Phi-3 Mini 3.8B | llama.cpp, Pi 5 16 GB | 4.4 / 5.6 | 2.6 / 3.0 GB peak RAM | same |
| Gemma 4 E2B | LiteRT-LM (QAT), Pi 5 8 GB | 9 | 99 prefill tokens/s, 1,432 MB peak | [Raspberry Pi / Google, 11 Aug 2026](https://raspberrypi.com/news/mastering-edge-ai-on-raspberry-pi-with-litert-and-gemma) |
| Gemma 4 E2B Q4_0 | llama.cpp, Pi 5 8 GB | 4 (main table) or 7 (appendix) | 24 or 58 prefill tokens/s, 4,406 MB peak | same |
| `gemma4:e2b` | Ollama, Pi 5 8 GB | 8-12 | first token 3-4 s (user report) | [dev.to, Gemma 4 on a Pi](https://dev.to/alanwest/gemma-4-runs-on-a-raspberry-pi-i-tested-it-56c5) |
| `gemma4:e4b` | Ollama, Pi 5 8 GB | 3-5 | heavy swap use | same |

- CONFLICT inside one source: the Raspberry Pi / Google article gives llama.cpp 24 prefill and 4 decode tokens/s in its main table but 58 and 7 in its appendix for the same model, and a reader comment disputes the llama.cpp numbers. — [Raspberry Pi news](https://raspberrypi.com/news/mastering-edge-ai-on-raspberry-pi-with-litert-and-gemma)
- A 25-model study on Pi 4 / Pi 5 (8 GB) gives ranges only: models up to 1.5B "in the 5-15 tokens/second range", sub-360M models above 20, 3B models "between 2-5 tokens/second". — [arXiv 2511.07425](https://arxiv.org/html/2511.07425v1)
- OUTLIERS that conflict with the table above: M5Stack lists Qwen2.5-0.5B on "RaspberryPi5 CPU (ollama)" at 1.54 tokens/s with an 8.2 s first token, and Virtualization Review measured 0.25-0.68 tokens/s for 1.1-3B models under Ollama on a 16 GB Pi 500+. — [M5Stack benchmark](https://docs.m5stack.com/en/stackflow/models/benchmark); [Virtualization Review, 16 Apr 2026](https://virtualizationreview.com/articles/2026/04/16/ai-on-a-raspberry-pi-part-3-testing-different-llms.aspx)
- Vision on a Pi 5, the only published figures:
  - Qwen3-VL-2B-Instruct on "RaspberryPi5 CPU (ollama)": first token after 24,909 ms, then 0.42 tokens/s. — [M5Stack benchmark](https://docs.m5stack.com/en/stackflow/models/benchmark)
  - Moondream 2 via the `moondream` Python package (int8): the 2B model takes 23.47 s to load, 18.61 s to encode an image and 1.34 s for a yes/no answer (about 20 s per frame); the 0.5B model 10.68 s, 8.75 s and 0.63 s. Paragraph-length answers "could take longer than 40 seconds", images above 512 x 512 take 30-45 s to encode, and the system used nearly 7 GB RAM with a desktop running. — [Core Electronics Moondream guide](https://core-electronics.com.au/guides/raspberry-pi/getting-started-with-moondream-on-the-pi-5-human-like-computer-vision/)
- Pi operating notes: a bare Pi 5 reaches the 85 C throttle point within 2-3 minutes; without active cooling decode speed drops 25-35%; a 7.5 GB model takes 30+ s to load from a Class 10 microSD but under 5 s from a USB 3 SSD. — [Gemma 3 on Pi 5 benchmark](https://www.kunalganglani.com/blog/gemma-3-raspberry-pi-5-benchmark.md); [SpecPicks](https://specpicks.com/reviews/raspberry-pi-5-local-llm-llama-cpp-tokens-per-second-2026)

### Inferences
- Time per photo on CPU is roughly: vision-encoder time + (image and prompt tokens / prefill rate) + (output tokens / decode rate). Using the Pi 5 llama.cpp figures for Gemma 4 E2B (24-58 prefill, 4-7 decode tokens/s), about 284 prompt tokens and 80 output tokens gives 5-12 s of prefill plus 11-20 s of decode, so roughly 20-35 s per photo before encoder time. Qwen3-VL's ~1,180 prompt tokens would need 20-50 s of prefill alone, which matches the 24.9 s first-token figure above.
- On the Pi, image token cost matters more than parameter count. That favours Gemma 4 (208-284 tokens) and MiniCPM-V 4.6 (248-332) over Qwen3.5 (408-486), and rules out Qwen3-VL and Qwen2.5-VL (1,100+).
- On a CPU-only laptop, expect roughly 10-60 s per photo with a 2-4B model, and minutes on old dual-core-class hardware. The product should treat photo tagging as a background job with a progress state and editable results, never as a blocking request.
- A modest GPU changes the experience completely: 4 GB VRAM gives about 2.5x; 8 GB gives 1-3 s per photo.
- A Pi 5 with 16 GB has the same CPU as the 8 GB model, so it is no faster; the extra RAM only allows a bigger model or two models loaded at once.
- Short JSON output keeps latency down: a 40-token intent result takes about 4 s at 10 tokens/s and about 10 s at 4 tokens/s.

### Gaps
- No published seconds-per-image measurement exists for `qwen3.5:*`, `gemma4:*` with image input, `minicpm-v4.6:1b`, `lfm3-vl:2b` or `bonsai-2:*` on a Raspberry Pi 5 or on a typical 8-16 GB CPU-only laptop. This must be benchmarked on the target hardware.
- The LFM3-VL card has an "Edge inference" comparison (512 x 512 image, llama.cpp Q4_0), but the numbers are in an image I could not read. — [LFM3-VL-2B card](https://huggingface.co/LiquidAI/LFM3-VL-2B)
- The CPU-only vision figures span 10 s to 8 minutes across sources with different prompts, image sizes and thread settings; none is a controlled comparison.

## 3. How do you call Ollama for this today?

### Takeaway
Send base64 images in the `images` array of a `/api/chat` message and a JSON schema in `format`, with `think: false` and temperature 0, to `http://127.0.0.1:11434`; the MIT-licensed `ollama` Python client (v0.6.3) wraps this and accepts Pydantic schemas. Ollama v0.40.19 is MIT-licensed, needs no account or key for local use, and can be locked to local-only with `OLLAMA_NO_CLOUD=1`.

### Cited Findings

#### Versions and licences
- Latest stable Ollama is v0.40.19 (release page header 26 Nov 2026; asset timestamps and Atom feed 27 Nov 2026 UTC). v0.40.20-rc0 (28 Nov 2026) is a pre-release. — [Ollama releases](https://github.com/ollama/ollama/releases); [v0.40.19](https://github.com/ollama/ollama/releases/tag/v0.40.19)
- Ollama's code is MIT ("MIT License, Copyright (c) Ollama"). — [ollama LICENSE](https://github.com/ollama/ollama/blob/main/LICENSE)
- The official Python client is `ollama` on PyPI: v0.6.3, uploaded 29 Sep 2026, MIT, `requires-python >=3.8`, depends on `httpx>=0.27` and `pydantic>=2.9`. — [PyPI ollama](https://pypi.org/project/ollama/); [ollama-python pyproject](https://github.com/ollama/ollama-python/blob/main/pyproject.toml)
- Since v0.30.0 (13 May 2026) Ollama runs models "using llama.cpp" alongside its MLX engine on Apple Silicon; recent releases are "bump llama-server" updates. — [Ollama releases](https://github.com/ollama/ollama/releases)
- Linux install is `curl -fsSL https://ollama.com/install.sh | sh`; there is an ARM64 package (`ollama-linux-arm64.tar.zst`, 1.59 GB for v0.40.19; amd64 is 1.54 GB). — [Ollama Linux docs](https://docs.ollama.com/linux); [v0.40.19 assets](https://github.com/ollama/ollama/releases/tag/v0.40.19)

#### Images
- "Provide an `images` array. SDKs accept file paths, URLs or raw bytes while the REST API expects base64-encoded image data." The docs example posts to `http://localhost:11434/api/chat` with `"images": ["<base64>"]` inside the user message and `"stream": false`. — [Ollama vision docs](https://docs.ollama.com/capabilities/vision)
- `/api/chat` request fields: `model`, `messages`, `tools`, `format` ("Can be `json` or a JSON schema"), `options`, `stream` (default `true`), `think`, `keep_alive`, `logprobs`. The response carries `message.content`, `message.thinking`, `total_duration`, `load_duration`, `prompt_eval_count`, `prompt_eval_duration`, `eval_count` and `eval_duration` in nanoseconds, which is enough to log tokens/s per request. — [Ollama chat API](https://docs.ollama.com/api/chat)
- Ollama transcodes WebP images for its llama-server engine (v0.32.14). — [Ollama releases](https://github.com/ollama/ollama/releases)
- `POST /api/show` returns a `capabilities` list (for example including `vision`). — [Ollama show API](https://docs.ollama.com/api-reference/show-model-details)

#### Structured outputs
- "Structured outputs let you enforce a JSON schema on model responses"; pass the schema object as `format`. The docs add: "It is ideal to also pass the JSON schema as a string in the prompt to ground the model's response", and recommend temperature 0. — [Ollama structured outputs](https://docs.ollama.com/capabilities/structured-outputs)
- The official vision example passes `format=ImageDescription.model_json_schema()` with `'images': ['path/to/image.jpg']` and `options={'temperature': 0}` on `gemma4`, then validates with `ImageDescription.model_validate_json(response.message.content)`. — [Ollama structured outputs](https://docs.ollama.com/capabilities/structured-outputs)
- Structured outputs were introduced on 6 Dec 2024 and also work through the OpenAI-compatible endpoint (`http://localhost:11434/v1`, `response_format`). — [Ollama blog](https://ollama.com/blog/structured-outputs); [Ollama structured outputs](https://docs.ollama.com/capabilities/structured-outputs)
- "Ollama's cloud currently does not support structured outputs." — [Ollama structured outputs](https://docs.ollama.com/capabilities/structured-outputs)
- Thinking interacts with structured output: v0.34.4 (23 Sep 2026) made "Structured outputs on thinking models now apply in a single pass", and v0.21.1 "Fixed structured outputs for Gemma 4 when think=false". — [Ollama releases](https://github.com/ollama/ollama/releases)
- `think: false` requests no thinking output; "Models that cannot disable thinking use their lowest supported level instead." `/api/show` reports a model's supported thinking values. — [Ollama thinking docs](https://docs.ollama.com/capabilities/thinking)
- Qwen3.5-4B and 9B think by default; Qwen3.5-0.8B and 2B run in non-thinking mode by default. — [Qwen3.5-4B card](https://huggingface.co/Qwen/Qwen3.5-4B); [Qwen3.5-2B card](https://huggingface.co/Qwen/Qwen3.5-2B)

#### Python client
- `pip install ollama`; `from ollama import chat`, `Client(host='http://localhost:11434')` or `AsyncClient` (same fields, async). Errors raise `ollama.ResponseError` with `.status_code` (404 when the model is missing). — [ollama-python README](https://github.com/ollama/ollama-python)
- When the server is unreachable the client raises `ConnectionError("Failed to connect to Ollama. Please check that Ollama is downloaded, running and accessible. https://ollama.com/download")`; it reads `OLLAMA_HOST` and defaults to port 11434. — [ollama-python _client.py](https://github.com/ollama/ollama-python/blob/main/ollama/_client.py)

#### Port, health check and server settings
- "Ollama binds 127.0.0.1 port 11434 by default. Change the bind address with the `OLLAMA_HOST` environment variable." — [Ollama FAQ](https://docs.ollama.com/faq)
- "The local API at `http://localhost:11434` does not require authentication." — [Ollama authentication](https://docs.ollama.com/api/authentication)
- Health checks: `GET /api/version` returns `{"version": "..."}`, and `GET /` returns the text "Ollama is running" (both also answer `HEAD`). — [Ollama version API](https://docs.ollama.com/api-reference/get-version); [server/routes.go](https://github.com/ollama/ollama/blob/main/server/routes.go)
- Errors are JSON `{"error": "..."}` with status 400, 404 (model does not exist), 429, 500, or 502 ("when a cloud model cannot be reached"). — [Ollama errors](https://docs.ollama.com/api/errors)
- Default context is 4k tokens below 24 GiB VRAM; override with `OLLAMA_CONTEXT_LENGTH` or `options.num_ctx`. — [Ollama context length](https://docs.ollama.com/context-length); [Ollama FAQ](https://docs.ollama.com/faq)
- Models unload after 5 minutes by default; `keep_alive` (or `OLLAMA_KEEP_ALIVE`) takes a duration, `-1` to stay loaded, or `0` to unload at once. An empty request preloads a model. — [Ollama FAQ](https://docs.ollama.com/faq)
- Concurrency: `OLLAMA_NUM_PARALLEL` defaults to 1 on non-MLX backends, `OLLAMA_MAX_LOADED_MODELS` to 3 for CPU inference, `OLLAMA_MAX_QUEUE` to 512. — [Ollama FAQ](https://docs.ollama.com/faq)
- Models are stored in `/usr/share/ollama/.ollama/models` on Linux (`OLLAMA_MODELS` overrides). Pulling needs the internet over HTTPS. — [Ollama FAQ](https://docs.ollama.com/faq)

#### Cloud models and how to stay local
- "Ollama runs locally. We don't see your prompts or data when you run locally." — [Ollama FAQ](https://docs.ollama.com/faq)
- Cloud models run on Ollama's servers and require an Ollama account (`ollama signin`); direct API access to `https://ollama.com/api` needs an API key, and some cloud features need a paid plan or credits. — [Ollama cloud](https://docs.ollama.com/cloud); [Ollama cloud models](https://docs.ollama.com/cloud/models)
- Naming: "In the Ollama app, CLI, official libraries, or local API, use the `:cloud` name, such as `gemma4:cloud`." Library examples also use a `-cloud` suffix: `gemma4:31b-cloud`, `qwen3-vl:235b-cloud`, `gpt-oss:120b-cloud`. In the library, cloud entries show "Low Usage" instead of a file size. — [Ollama cloud models](https://docs.ollama.com/cloud/models); [gemma4 tags](https://ollama.com/library/gemma4/tags); [Ollama authentication](https://docs.ollama.com/api/authentication)
- Kill switch: "Ollama can run in local only mode by disabling Ollama's cloud features." Set `"disable_ollama_cloud": true` in `~/.ollama/server.json` or the environment variable `OLLAMA_NO_CLOUD=1`, then restart; the logs show `Ollama cloud disabled: true`. The variable arrived in v0.16.2 (14 Feb 2026) and is described in source as "Disable Ollama cloud features (remote inference and web search)". — [Ollama FAQ](https://docs.ollama.com/faq#how-do-i-disable-ollama-cloud-features); [envconfig/config.go](https://github.com/ollama/ollama/blob/main/envconfig/config.go); [Ollama releases](https://github.com/ollama/ollama/releases)
- `GET /api/tags` lists installed models; remote ones carry `remote_model` ("Name of the upstream model, if the model is remote") and `remote_host`. — [Ollama list models API](https://docs.ollama.com/api/tags)

#### New since 2025: decision models
- Ollama v0.35.0+ adds "System One" decision models at `POST /v1/systemone` that return a label, a yes/no probability or a rubric score with probabilities instead of generated text. `tev1:0.8b` is an 834 MB GGUF (Qwen3.5 architecture) with Apache-2.0 and MIT licence blobs. — [Ollama decision docs](https://docs.ollama.com/capabilities/decision); [tev1:0.8b manifest](https://ollama.com/library/tev1:0.8b)

### Inferences
- Minimal request, assembled from the documented fields above (not a copied example):

```json
POST http://127.0.0.1:11434/api/chat
{
  "model": "qwen3.5:4b",
  "stream": false,
  "think": false,
  "keep_alive": "10m",
  "options": {"temperature": 0, "num_ctx": 4096},
  "messages": [{
    "role": "user",
    "content": "Identify the main household item in this photo. Reply as JSON matching the schema.",
    "images": ["<base64 JPEG>"]
  }],
  "format": {
    "type": "object",
    "properties": {
      "name": {"type": "string"},
      "category": {"type": "string", "enum": ["clothing", "grocery", "gadget", "document", "other"]},
      "colour": {"type": "string"},
      "tags": {"type": "array", "items": {"type": "string"}, "maxItems": 6}
    },
    "required": ["name", "category", "colour", "tags"]
  }
}
```

- Local-only guarantee, in layers: (1) set `OLLAMA_NO_CLOUD=1` in the service environment and document it; (2) never run `ollama signin`; (3) keep an allow-list of model tags in the app and refuse any name ending in `:cloud` or `-cloud`; (4) at start-up call `/api/tags` and reject any entry that has `remote_host` or `remote_model`; (5) the only network use is the one-time `ollama pull`.
- Detecting "Ollama not running": catch `ConnectionError` from the Python client, or probe `GET /api/version` with a short timeout; then check `/api/tags` for the required tag and treat a 404 as "model not installed" with a pull hint.
- Keep Ollama on its default 127.0.0.1 binding. Phones should talk only to the FastAPI backend, which calls Ollama on localhost, so `OLLAMA_HOST=0.0.0.0` and `OLLAMA_ORIGINS` changes are unnecessary.
- With `OLLAMA_NUM_PARALLEL` defaulting to 1, the backend should queue AI jobs one at a time and use `AsyncClient` so FastAPI is not blocked.
- Convert phone photos server-side to JPEG at about 720-1024 px on the long edge before sending. The independent benchmark used 720 px, and smaller images cut encoder time on CPU.
- The decision API could handle the "add or find?" intent split with a calibrated probability, but slot extraction (item, place) still needs a generative model.

### Gaps
- UNVERIFIED: whether Ollama exposes Gemma 4's visual token budget (70-1120) as a request option. The only related note is v0.34.4's "Gemma 4 on Apple Silicon now picks the best image resolution per image".
- UNVERIFIED: HEIC/HEIF input. The docs mention only base64 image data, and the release notes mention only WebP transcoding.
- UNVERIFIED: which JSON-schema features the `format` grammar supports (for example `maxItems`, `enum`, nested `$ref`); the docs give examples but no feature list.
- The Hugging Face guide for `ollama run hf.co/{user}/{repo}` does not say whether vision GGUFs with a separate projector file work that way. — [HF Ollama guide](https://huggingface.co/docs/hub/ollama)

## 4. Which small text LLMs are best for intent parsing in English, Hindi and Hinglish?

### Takeaway
No benchmark tests small local models on Hinglish intent or slot parsing, so the choice rests on declared language coverage, licence and proxy benchmarks. On those, the Qwen family (Apache-2.0, Hindi listed, tool calling) and Gemma 4 E2B (Apache-2.0, 140+ languages) are the only clean options; Phi-4-mini, Granite 4.x, SmolLM3 and Ministral 3 do not list Hindi, and Llama 3.2 and Gemma 3 list or cover it but carry custom licences.

### Cited Findings

#### Candidates

| Ollama tag | Parameters / download | Weights licence | Ollama capability tags | Hindi declared? | Source |
|---|---|---|---|---|---|
| `qwen3:0.6b` / `1.7b` / `4b-instruct` | 752M, 523 MB / 2.03B, 1.4 GB / 4.02B, 2.5 GB | Apache-2.0 | tools, thinking | Yes: 119 languages; Hindi, Bengali, Marathi, Gujarati, Punjabi, Urdu, Tamil, Telugu, Kannada, Malayalam listed | [qwen3 tags](https://ollama.com/library/qwen3/tags); [Qwen3 blog, 29 Apr 2025](https://qwenlm.github.io/blog/qwen3/) |
| `qwen3.5:0.8b` / `2b` / `4b` | see question 1 | Apache-2.0 | vision, tools, thinking | "201 languages and dialects" (not enumerated) | [Ollama qwen3.5 page](https://ollama.com/library/qwen3.5) |
| `gemma4:e2b` / `e4b` | see question 1 | Apache-2.0 | vision, tools, thinking, audio | "Out-of-the-box support for 35+ languages, pre-trained on 140+ languages" | [gemma-4-E2B-it card](https://huggingface.co/google/gemma-4-E2B-it); [gemma4 tags](https://ollama.com/library/gemma4/tags) |
| `gemma3:270m` / `1b` / `4b` | 268M, 292 MB / 1000M, 806 MB / 3.4 GB | Gemma Terms of Use (custom) | vision only (no tools tag) | "over 140 languages"; Hindi not named | [gemma3 tags](https://ollama.com/library/gemma3/tags); [Gemma 3 card](https://gemma.ai/models/gemma-3/) |
| `gemma3n:e2b` / `e4b` | 7.8 GB / 9.8 GB | Gemma Terms of Use (custom) | vision | "over 140 spoken languages" | [Ollama gemma3n page](https://ollama.com/library/gemma3n) |
| `llama3.2:1b` / `3b` | 1.24B Q8_0, 1.3 GB / 3.21B Q4_K_M, 2.0 GB | Llama 3.2 Community License (custom) | tools | Yes: one of 8 official languages (en, de, fr, it, pt, hi, es, th) | [llama3.2:1b manifest](https://ollama.com/library/llama3.2:1b); [Llama-3.2-3B-Instruct on HF](https://huggingface.co/meta-llama/Llama-3.2-3B-Instruct) |
| `phi4-mini:3.8b` | 3.84B Q4_K_M, 2.5 GB | MIT | tools | No: 23 listed languages exclude Hindi | [phi4-mini manifest](https://ollama.com/library/phi4-mini:3.8b); [Phi-4-mini card](https://huggingface.co/microsoft/Phi-4-mini-instruct) |
| `granite4:350m` / `1b` / `micro` (3B) / `tiny-h` | 352M, 708 MB (BF16) / 1.63B, 3.3 GB (BF16) / 3.4B, 2.1 GB / 4.2 GB | Apache-2.0 | tools | No: 12 languages, no Hindi | [granite4 tags](https://ollama.com/library/granite4/tags); [granite-4.0-micro card](https://huggingface.co/ibm-granite/granite-4.0-micro) |
| `granite4.1:3b` (29 Apr 2026) / `granite4.2:3b` (HF 7 Aug 2026) | 2.1 GB / 2.2 GB | Apache-2.0 | tools (4.1); none shown (4.2) | No: same 12 languages | [granite4.1 tags](https://ollama.com/library/granite4.1/tags); [granite-4.1-3b card](https://huggingface.co/ibm-granite/granite-4.1-3b); [granite-4.2-3b](https://huggingface.co/ibm-granite/granite-4.2-3b) |
| `lfm3:1.7b` | 1.73B, 1.1 GB (GGUF) | LFM Open License v1.0 (custom) | tools, thinking | Yes: Hindi among 16 listed languages | [Ollama lfm3 page](https://ollama.com/library/lfm3); [lfm3:1.7b manifest](https://ollama.com/library/lfm3:1.7b) |
| `lfm2.5-thinking:1.2b` | 1.17B, 731 MB | LFM Open License v1.0 (custom) | tools, thinking | No: 8 languages | [manifest](https://ollama.com/library/lfm2.5-thinking:1.2b); [HF](https://huggingface.co/LiquidAI/LFM2.5-1.2B-Thinking) |
| `smollm2:135m` / `360m` / `1.7b` | 271 MB / 726 MB / 1.8 GB | Apache-2.0 | tools | No: English | [smollm2 tags](https://ollama.com/library/smollm2/tags); [SmolLM2 card](https://huggingface.co/HuggingFaceTB/SmolLM2-1.7B-Instruct) |
| `functiongemma:270m` | 268M, 301 MB | Gemma Terms of Use (custom) | tools | not stated | [manifest](https://ollama.com/library/functiongemma:270m) |
| `ministral-3:3b` | 3.85B, 3.0 GB | Apache-2.0 | vision, tools | No: 11 languages | [HF](https://huggingface.co/mistralai/Ministral-3-3B-Instruct-2512) |

- SmolLM3-3B (8 Jul 2025, Apache-2.0) is not in the Ollama library. Its card says "6 natively supported (English, French, Spanish, German, Italian, and Portuguese)" and documents tool calling. — [SmolLM3-3B card](https://huggingface.co/HuggingFaceTB/SmolLM3-3B); [ollama.com/library/smollm3 (404)](https://ollama.com/library/smollm3)
- The Ollama `format` schema works on any local model regardless of the "tools" tag. — [Ollama structured outputs](https://docs.ollama.com/capabilities/structured-outputs)
- Hindi-specialised models are not in the official library: Nemotron-4-Mini-Hindi-4B-Instruct (NVIDIA Open Model License), sarvam-1 (no licence stated in its HF metadata), sarvam-m (Apache-2.0, built on Mistral Small 3.1 24B, too large) and sarvam-translate (GPL-3.0). — [Nemotron-4-Mini-Hindi-4B](https://huggingface.co/nvidia/Nemotron-4-Mini-Hindi-4B-Instruct); [sarvam-1](https://huggingface.co/sarvamai/sarvam-1); [sarvam-m](https://huggingface.co/sarvamai/sarvam-m); [sarvam-translate](https://huggingface.co/sarvamai/sarvam-translate)

#### Evidence of Hindi ability
- NVIDIA's Hindi benchmark suite (arXiv, v2 15 Oct 2025; BFCL-Hi is function calling in Hindi, IFEval-Hi is instruction following): — [arXiv 2508.19831](https://arxiv.org/html/2508.19831)

| Model | MT-Bench-Hi (1-10) | BFCL-Hi | GSM8K-Hi | IFEval-Hi |
|---|---|---|---|---|
| Gemma-2-2b-it | 4.37 | 32.96 | 26.99 | 38.92 |
| Llama-3.2-3B-Instruct | 5.14 | 33.81 | 40.11 | 40.80 |
| Nemotron-4-Mini-Hindi-4B | 6.01 | 52.82 | 47.31 | 51.65 |
| Llama-3.1-8B-Instruct | 6.44 | 31.23 | 61.33 | 48.82 |
| Gemma-2-9b-it | 7.37 | 50.51 | 64.44 | 61.79 |
| Gemma-3-27b-it | 8.31 | 62.42 | 78.12 | 67.72 |

- IndicParam (EMNLP 2026; low-resource Indic languages, not Hindi): among models under 8B, Qwen3-4B-2507 has "the highest average accuracy" at about 30-31%, with Gemma-3-4b at about 28.5-28.9% and Llama-3.2-3B at about 27%. — [arXiv 2512.00333](https://arxiv.org/abs/2512.00333)
- Vendor multilingual averages (Qwen cards, thinking mode): MMMLU is 76.1 for Qwen3.5-4B, 63.1 for Qwen3.5-2B, 44.3 for Qwen3.5-0.8B, 70.8 for Qwen3-4B-2507 and 57.0 for Qwen3-1.7B. In non-thinking mode, IFEval is 83.4 for Qwen3-4B-2507, 68.2 for Qwen3-1.7B, 61.2 for Qwen3.5-2B and 52.1 for Qwen3.5-0.8B. — [Qwen3.5-2B card](https://huggingface.co/Qwen/Qwen3.5-2B); [Qwen3.5-4B card](https://huggingface.co/Qwen/Qwen3.5-4B)
- Function calling (BFCL-V4, vendor): Qwen3.5-9B 66.1, Qwen3.5-4B 50.3, Qwen3.5-2B 43.6, Qwen3-4B-2507 39.9, Qwen3.5-0.8B 25.3. — [Qwen3.5-4B card](https://huggingface.co/Qwen/Qwen3.5-4B); [Qwen3.5-2B card](https://huggingface.co/Qwen/Qwen3.5-2B)
- Google's figures: Gemma 4 scores MMMLU 67.4% (E2B) and 76.6% (E4B); Gemma 3n scores Global-MMLU 55.1 (E2B) and 60.3 (E4B). — [Ollama gemma4 page](https://ollama.com/library/gemma4); [Ollama gemma3n page](https://ollama.com/library/gemma3n)

#### Evidence on Hinglish
- COMI-LINGUA (IIT Gandhinagar; 125K+ instances, Roman and Devanagari) reports that "closed-weight LLMs significantly outperform traditional tools and open-weight models" zero-shot, and that a single in-context example lifts named-entity F1 sharply (Claude 3.5 Sonnet 56.7 to 85.0; GPT-4o 60.1 to 76.0). — [arXiv 2503.21670](https://arxiv.org/html/2503.21670v3)
- A Hinglish chatbot study fine-tuned Qwen2.5-3B, Qwen2.5-7B and Gemma3-4B with LoRA/QLoRA on synthetic Hinglish dialogue, cites "inconsistent spelling, lack of standardization" as the core difficulty, and concludes small fine-tuned models can be competitive. — [arXiv 2504.19070](https://arxiv.org/html/2504.19070v1)
- A community Ollama model, `saiganesht/robot-llama`, is a fine-tuned Llama 3.2 3B "converting natural language (English, Telugu, Hindi, Romanized) into structured robot movement JSON commands"; its "100% benchmark accuracy" is self-reported, with 10 downloads. — [Ollama search "hindi"](https://ollama.com/search?q=hindi)

### Inferences
- Ranking for this task under the licence constraint: (1) reuse the vision model for text (`qwen3.5:4b` or `gemma4:e2b`), which keeps one model in memory; (2) `qwen3:4b-instruct` (2.5 GB) as the strongest small text-only parser; (3) `qwen3:1.7b` (1.4 GB) for the Pi. `llama3.2:3b` is the only small model with official Hindi support plus published Hindi scores, but those scores are weak (BFCL-Hi about 34) and its licence is custom.
- The Ollama `qwen3:4b-instruct` tag shows a 256K context, which matches the 2507 instruct release (Apache-2.0 on HF) rather than the original 32K model; this identification is inferred from the context length. — basis: [qwen3 tags](https://ollama.com/library/qwen3/tags), [Qwen3-4B-Instruct-2507](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507)
- A 3B general model at about 34% on Hindi function calling means zero-shot Hindi slot filling will be unreliable. COMI-LINGUA's one-shot gains suggest putting 5-10 Hinglish examples in the system prompt is the cheapest fix; a schema with an `intent` enum and free-text `item` and `place` keeps the output short.
- Romanised Hindi has no standard spelling ("kaha", "kahan", "kahaan"), so matching the parsed item against the inventory should use fuzzy or phonetic search rather than exact strings, and keyword rules for obvious cues ("kaha hai", "where is", "rakha", "kept") can pre-classify intent before or instead of the model.
- Phi-4-mini (MIT) and Granite 4.x (Apache-2.0) are attractive on licence and English tool calling but are a risk for Hindi, since neither lists it.

### Gaps
- No benchmark was found for small local models (4B and under) on Hinglish intent classification or slot extraction. A purpose-built test set of 100-200 English, Hindi and Hinglish utterances is needed before choosing.
- No Hindi-specific score was found for Qwen3, Qwen3.5, Gemma 3 4B/1B, Gemma 4 or LFM3; their Hindi ability rests on language lists and multilingual averages. UNVERIFIED: that Qwen3.5's "201 languages and dialects" explicitly includes Hindi (the card does not enumerate them).
- UNVERIFIED (seen only in search-result summaries, pages not opened): a 2026 JMIR study of zero-shot Hinglish query classification reporting hierarchical F1 of 0.657 for Gemma-2-9B, 0.630 for Llama-3.1-8B and 0.739 for Gemma-3-27B ([JMIR 2026](https://www.jmir.org/2026/1/e86545/), fetch returned empty), and a paper where fine-tuned DistilBERT (84%) beat zero/few-shot LLMs on Hinglish sarcasm ([arXiv 2602.21933](https://arxiv.org/abs/2602.21933)).
- UNVERIFIED: Gemma 4's audio input through Ollama's chat API. The library tags it "audio" and the card describes multilingual speech recognition, but the docs I read show audio (WAV) only in the decision endpoint's schema.

## 5. How reliable are small vision models at listing every item in a cluttered shelf photo?

### Takeaway
Not reliable enough to trust unreviewed: small models miss items, invent plausible ones and over-generate, and their counting degrades as scenes get denser. The best-supported mitigation is overlapping tiles that never zoom out, a capped item list per call, and user confirmation.

### Cited Findings
- On simple counting benchmarks the 4B class is strong but the sub-2B class is not: CountBench is 96.3 for Qwen3.5-4B, 91.4 / 86.8 for Qwen3.5-2B (thinking / non-thinking), 77.0 / 68.6 for Qwen3.5-0.8B, 89.4 for Qwen3-VL-4B and 84.1 for Qwen3-VL-2B. — [Qwen3.5-2B card](https://huggingface.co/Qwen/Qwen3.5-2B); [Qwen3.5-4B card](https://huggingface.co/Qwen/Qwen3.5-4B)
- CountBenchQA in Liquid AI's table: Gemma 4 E2B 78.2, MiniCPM-V 4.7 1B 86.4, Qwen3.5-2B 87.1, Qwen3.5-4B 92.6, LFM3-VL-2B 93.0. POPE (does a named object exist in the image?) sits at 84-89 F1 for all of them. — [LFM3-VL-2B card](https://huggingface.co/LiquidAI/LFM3-VL-2B)
- Gemma 3 4B (pre-trained) scores CountBenchQA 26.1 and TallyQA 42.5 on Google's card. — [Gemma 3 card](https://gemma.ai/models/gemma-3/)
- HallusionBench: Qwen3.5-4B 65.0, Qwen3.5-2B 58.0 / 51.3, Qwen3.5-0.8B 53.1 / 46.7, Qwen3-VL-2B 54.9. — [Qwen3.5-2B card](https://huggingface.co/Qwen/Qwen3.5-2B)
- "Why VLMs Miss Small Objects, and When Zooming In Is Safe" (arXiv, 7 Oct 2026; about 187,000 requests to 12 VLMs): objects are missed because an object "gets too few visual tokens" and because one call "must search and report too much". Splitting an image cannot lower expected recall if no view zooms out and views overlap by one object. Splits that never zoom out raised recall on average; splits that zoom out lowered it in 19 of 21 settings. The proposed rule raised recall significantly in five of ten settings, by up to 0.28 (0.62 to 0.90). — [arXiv 2610.09313](https://arxiv.org/abs/2610.09313)
- GroundCount (arXiv, 11 Mar 2026): adding object-detector output (such as YOLO) to the prompt improved counting accuracy by 6.2-7.5 points in four of five VLMs (best: Ovis2.5-2B at 81.3%), cut inference time by 22%, and explicit structured prompts beat feature-level fusion. — [arXiv 2603.10978](https://arxiv.org/abs/2603.10978)
- "Edge Reliability Gap" (arXiv, 24 Mar 2026): on 4,000 VQAv2 / COCO samples, the 500M SmolVLM2 answered "Yes" on 100% of false yes/no probes on COCO against 14% for 4-bit Qwen2.5-VL-7B, and its accuracy collapse on negation was 12.5 points larger. — [arXiv 2603.26769](https://arxiv.org/abs/2603.26769)
- "Counting to Four is still a Chore for VLMs" (arXiv, 11 Apr 2026) attributes counting errors to both limited visual perception and under-use of visual evidence during language reasoning. — [arXiv 2604.10039](https://arxiv.org/abs/2604.10039)
- In practice, asking for more labels raises coverage but "a model asked for more scores better partly by guessing more", and Qwen-family models "over-generate and truncate the JSON response" unless the prompt caps the count. Coverage rose from 75-88% to 88-97% when the prompt requested a label count. — [PhotoPrism Ollama models guide](https://docs.photoprism.app/user-guide/ai/ollama-models/); [PhotoPrism comparison](https://docs.photoprism.app/developer-guide/vision/model-comparison/)
- Gemma 4's card recommends higher visual token budgets for fine detail and lower ones for classification. llama.cpp exposes `--image-min-tokens` and `--image-max-tokens` for models with dynamic resolution. — [gemma-4-E2B-it card](https://huggingface.co/google/gemma-4-E2B-it); [llama.cpp server README](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md)

### Inferences
- Recommended shelf pipeline: (1) keep the full-resolution original; (2) cut it into a 2x2 or 3x2 grid of tiles that overlap by roughly one object width, cropping from the original so no tile is downscaled relative to the whole image; (3) one call per tile asking for "items clearly visible, at most N", with a JSON schema array and `maxItems`; (4) merge and de-duplicate names across tiles; (5) show the result as suggestions the user ticks, edits or adds to.
- Never ask leading yes/no questions ("is there a passport?"); tiny models answer yes. Ask open "list what you see" questions.
- POPE F1 in the mid-80s for every small model means object-existence errors (inventing or denying an item) remain common even on a simple benchmark, so a shelf list will contain some wrong entries.
- Do not store counts from the model. Treat quantity as a user-entered field.
- Tiling multiplies latency by the tile count, so on CPU-only hardware a 6-tile shelf is a several-minute background job; on a Pi 5 it may only be practical with the 1B model or not at all.
- Use the 4B class for shelves where hardware allows. The sub-1B models' counting and hallucination scores are 15-30 points lower.
- A detector-assisted approach (GroundCount style) is a possible later upgrade, but common detector licences (for example AGPL for Ultralytics YOLO) would need checking against the MIT requirement; that was outside this research.

### Gaps
- No study was found that measures item-listing recall and false-positive rate for small open models on household shelves, cupboards or fridges. The tiling evidence comes from construction drawings and controlled images with larger models (12 VLMs including frontier ones).
- The tiling paper's abstract gives no recommended number of objects per call, and no code repository was listed on its arXiv page.
- UNVERIFIED (search-result summary only): an ACL 2026 paper reporting that prompt-induced count bias grows with object count, with about four objects as the point where models stop correcting a misleading prompt ([ACL Anthology 2026.acl-long.1941](https://aclanthology.org/2026.acl-long.1941.pdf)).

## 6. When is plain llama.cpp a better choice than Ollama, especially on a Raspberry Pi?

### Takeaway
Use llama.cpp directly when you need a model Ollama's library lacks (SmolVLM, a current Moondream 2, SmolLM3, MiniCPM-V 4.7), tight control of image tokens, quantisation and threads, or the smallest footprint on a Pi; published Pi tests put it 10-45% ahead of default-configured Ollama. Otherwise Ollama's model management, simpler API and official Python client make it the easier default, and since v0.30 it runs llama.cpp underneath anyway.

### Cited Findings
- llama.cpp is MIT ("Copyright (c) 2023-2026 The ggml authors"). It reached v1.0.0 on 13 Nov 2026 and v1.1.0 on 26 Nov 2026; nightly build b12849 is dated 29 Nov 2026. Releases include prebuilt "Ubuntu arm64 (CPU)" binaries. — [llama.cpp LICENSE](https://github.com/ggml-org/llama.cpp/blob/master/LICENSE); [llama.cpp releases](https://github.com/ggml-org/llama.cpp/releases)
- Install and run: `curl -LsSf https://llama.app/install.sh | sh`, then `llama serve -hf ggml-org/Qwen3.5-0.8B-GGUF` for an OpenAI-compatible server. — [llama.cpp README](https://github.com/ggml-org/llama.cpp)
- Multimodal: "llama.cpp supports multimodal input via `libmtmd`" for image, audio and video. Either `-hf <repo>` (projector fetched automatically) or `llama-server -m model.gguf --mmproj mmproj.gguf`; `--no-mmproj-offload` keeps the projector off the GPU. The server README still calls multimodal support "experimental". — [llama.cpp multimodal docs](https://github.com/ggml-org/llama.cpp/blob/master/docs/multimodal.md); [llama.cpp server README](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md)
- Ready-made vision GGUFs listed by the project: Gemma 3 (4B/12B/27B), Gemma 4 (E2B/E4B/26B/31B), SmolVLM and SmolVLM2 (256M/500M/2.2B), Qwen2-VL, Qwen2.5-VL, InternVL 2.5/3, Pixtral 12B, Mistral Small 3.1, Llama 4 Scout and "Moondream2 20250414". — [llama.cpp multimodal docs](https://github.com/ggml-org/llama.cpp/blob/master/docs/multimodal.md)
- Server API: `/v1/chat/completions` accepts `image_url` as "a remote URL, base64 (raw or URI-encoded via `data:image/...;base64`) or path to local file"; `response_format` supports schema-constrained JSON; `/completion` takes `json_schema` or a `grammar`; `GET /health` is a public health check; `chat_template_kwargs` can pass `{"enable_thinking": false}`. — [llama.cpp server README](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md)
- Server flags relevant to an offline Pi: `--offline` ("forces use of cache, prevents network access"), `--image-min-tokens` / `--image-max-tokens`, `--api-key`, and a router mode (`--models-dir`, `--models-max` default 4) that loads and unloads several models. — [llama.cpp server README](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md)
- The current README says the server "by default listens on `127.0.0.1:9931`", while its own Docker examples and vendor guides still use port 8080. — [llama.cpp server README](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md); [LFM3-VL-2B card](https://huggingface.co/LiquidAI/LFM3-VL-2B)
- Pi 5 comparisons:
  - "llama.cpp is approximately 10% to 20% faster than Ollama"; that team chose llama.cpp for production and kept Ollama for development. — [Stratosphere Pi 5 study](https://stratospherelinuxips.readthedocs.io/en/develop/immune/research_rpi_llm_performance.html)
  - Pi 5 4 GB, TinyLlama 1.1B Q4_K_M: llama.cpp 8.2 tokens/s (890 MB peak RAM, 2.9 s load); Ollama defaults 5.7 tokens/s (1.1 GB, 5.4 s); Ollama with `OLLAMA_CONTEXT_LENGTH=512` 7.2 tokens/s (890 MB). Setup time was 2.5 hours for a tuned llama.cpp build against 8 minutes for Ollama. — [dev.to, llama.cpp vs Ollama on Pi](https://dev.to/baretensor/llamacpp-vs-ollama-on-raspberry-pi-the-performance-trade-off-nobody-talks-about-4hg0)
  - For Gemma 4 E2B on a Pi 5, Google's LiteRT-LM runtime reports 99 prefill / 9 decode tokens/s at 1,432 MB against llama.cpp's 24-58 / 4-7 at 4,406 MB (vendor comparison, disputed in a reader comment). — [Raspberry Pi news](https://raspberrypi.com/news/mastering-edge-ai-on-raspberry-pi-with-litert-and-gemma)
- Ollama v0.30.0 moved to llama.cpp for non-Apple hardware, and v0.40.18 bumped it to llama.cpp build b12651. Ollama's ARM64 package is 1.59 GB. — [Ollama releases](https://github.com/ollama/ollama/releases)
- Ollama v0.40.15 (3 Nov 2026) added: "Recurrent and vision GGUF models can now serve more than one request at a time." — [Ollama releases](https://github.com/ollama/ollama/releases)

### Inferences
- Because Ollama now wraps llama.cpp's server, the raw inference gap should be mostly configuration (context size, threads, quantisation) rather than engine. The Pi tests above predate or do not state the Ollama version, so the 10-45% figure may overstate today's gap.
- Choose llama.cpp on the Pi when: the model is not in Ollama's library; you need to cap image tokens for speed; you want Q4_0 or QAT files or a smaller projector quantisation; disk and RAM are tight; or you want a single pinned binary and `--offline`.
- Choose Ollama when: the same code must run on laptops and Pis with one-line installs; you want `ollama pull`, automatic unloading and the `format` field through the official Python client; and the household is non-technical.
- An abstraction layer is cheap: both expose an OpenAI-compatible `/v1/chat/completions` with base64 images and JSON-schema output, so the backend can target that shape and support either runtime with only a base URL and model name changing.
- Both are MIT, so licensing does not separate them. Neither bundles model weights, so the app can ship without redistributing any model and let the user pull weights under each model's own licence.

### Gaps
- UNVERIFIED: download size of llama.cpp's ARM64 binaries (the release asset list did not load).
- No Pi 5 comparison of Ollama v0.30+ against llama.cpp v1.x on the same vision model was found.
- UNVERIFIED: LiteRT-LM's licence and whether it supports any model here other than Gemma.

## Ranked recommendation

### Takeaway
Default to Ollama v0.40.x with `qwen3.5:4b` as the single model for photo tagging and intent parsing, keep `gemma4:e2b` as the drop-in alternative, and fall back to `minicpm-v4.6:1b` plus `qwen3:1.7b` on a Raspberry Pi 5; all are Apache-2.0 on MIT-licensed runtimes. Benchmark before committing, because nobody has published per-photo timings for these models on the target hardware.

### Cited Findings
- All recommended pieces are permissively licensed: Ollama MIT, ollama-python MIT, llama.cpp MIT; Qwen3.5, Qwen3, Gemma 4 and MiniCPM-V 4.6 weights Apache-2.0. — [ollama LICENSE](https://github.com/ollama/ollama/blob/main/LICENSE); [PyPI ollama](https://pypi.org/project/ollama/); [llama.cpp LICENSE](https://github.com/ggml-org/llama.cpp/blob/master/LICENSE); [Qwen3.5-4B](https://huggingface.co/Qwen/Qwen3.5-4B); [Qwen3-1.7B](https://huggingface.co/Qwen/Qwen3-1.7B); [gemma-4-E2B-it](https://huggingface.co/google/gemma-4-E2B-it); [MiniCPM-V-4.6](https://huggingface.co/openbmb/MiniCPM-V-4.6)
- `qwen3.5:4b` had the best label coverage on the default prompt (88%) in the independent test, and CountBench 96.3 and RealWorldQA 79.5 on its card. — [PhotoPrism comparison](https://docs.photoprism.app/developer-guide/vision/model-comparison/); [Qwen3.5-4B card](https://huggingface.co/Qwen/Qwen3.5-4B)
- `gemma4:e2b` has the lowest image token cost (208-284), "Light, reliable JSON output" and documented Pi 5 runs, but makes confident fine-grained errors. — [PhotoPrism comparison](https://docs.photoprism.app/developer-guide/vision/model-comparison/); [PhotoPrism Ollama models guide](https://docs.photoprism.app/user-guide/ai/ollama-models/); [Raspberry Pi news](https://raspberrypi.com/news/mastering-edge-ai-on-raspberry-pi-with-litert-and-gemma)
- `minicpm-v4.6:1b` is the smallest (1.6 GB) and fastest (0.6-0.8 s on an RTX 4060) with 78% coverage, but 18.9% of its labels were multi-word. — [PhotoPrism comparison](https://docs.photoprism.app/developer-guide/vision/model-comparison/)
- 1-1.7B text models run at about 8-11.5 tokens/s on a Pi 5; 3-4B models at about 3.5-5. — [Stratosphere Pi 5 study](https://stratospherelinuxips.readthedocs.io/en/develop/immune/research_rpi_llm_performance.html); [Gemma 3 on Pi 5 benchmark](https://www.kunalganglani.com/blog/gemma-3-raspberry-pi-5-benchmark.md)

### Inferences

**1. Best default (laptop, CPU-only, 8-16 GB): Ollama + `qwen3.5:4b` for both jobs.**
- One 3.3 GB Apache-2.0 model covers vision, tool calling and multilingual text, so only one model sits in RAM (estimated 4.5-5.5 GB at a 4K context).
- Call it with `think: false`, temperature 0, a small JSON schema with `maxItems`, and the schema repeated in the prompt.
- Run tagging as a queued background job; expect roughly 10-60 s per photo on CPU and 1-3 s with an 8 GB GPU.
- Set `OLLAMA_NO_CLOUD=1` and allow-list tags.
- Make the model name a setting, with `gemma4:e2b` (4.6 GB) as the documented alternative. Prefer it if testing shows Qwen truncating JSON, if CPU latency is the binding constraint, or if on-device audio input becomes useful.

**2. Lighter fallback (Raspberry Pi 5):**
- 8 GB Pi: `minicpm-v4.6:1b` for photos and `qwen3:1.7b` for intent parsing (about 3 GB of downloads in total). Normalise MiniCPM's multi-word labels in code, and give the text model 5-10 Hinglish examples.
- 16 GB Pi, or if quality matters more than speed: `gemma4:e2b` alone for both jobs (4-12 tokens/s reported).
- Treat shelf-listing with tiles as optional or disabled on the Pi.
- Fit active cooling and an SSD.
- If Ollama's footprint or speed is a problem on the Pi, switch that deployment to `llama serve` with the same models and a capped `--image-max-tokens`.

**3. What to avoid, and why:**
- Any `:cloud` / `-cloud` tag and `ollama signin`: these need an account, send data off the machine, and do not support structured outputs.
- `qwen3-vl:*` and `qwen2.5vl:*` on CPU-only hardware: 1,100+ prompt tokens per image, with a 24.9 s first token on a Pi 5. Also `qwen2.5vl:3b` specifically, for its non-commercial research licence on HF.
- Bare `qwen3-vl:2b` / `4b` tags and thinking mode generally: the reasoning build was about 5x slower for a shorter caption.
- `llama3.2-vision`: 7.8 GB, custom licence with an EU carve-out, English-only for images, and flagged unsupported in Ollama 0.30.
- `llava`, `llava-phi3`, `llava-llama3`, `bakllava` and the Ollama `moondream` snapshot: 2023-2024 models, unchanged for two years, with unclear licences on two of them.
- Moondream 3 (BSL 1.1) and 3.1 (custom licence), `minicpm-v:8b` v2.6 (OpenBMB custom licence), `nemotron-3.5-bolt` (OpenMDW-1.1), `lfm3-vl` / `lfm3` (LFM Open License with a revenue threshold), Gemma 3 / 3n / FunctionGemma (Gemma Terms) and Llama 3.2 (Llama licence). These are usable by a household but are custom licences that an MIT project should not make its default or redistribute.
- `sarvam-translate`: GPL-3.0.
- `gemma3n:*` in Ollama: 7.8-9.8 GB downloads for an older model.
- Sub-1B vision models (SmolVLM 256M/500M, `qwen3.5:0.8b`) for shelves: yes-bias, and counting and hallucination scores 15-30 points lower.
- Phi-4-mini, Granite 4.x, SmolLM3, SmolLM2 and Ministral 3 for Hindi or Hinglish: Hindi is not in their supported-language lists.
- Trusting model-reported counts or unreviewed shelf lists.
- Exposing Ollama on the LAN.

### Gaps
- This recommendation is not validated on the target hardware or on household-item photos. Before the tool-selection decision is final, run a bake-off of `qwen3.5:4b`, `gemma4:e2b` and `minicpm-v4.6:1b` on about 50 real household photos and about 150 English, Hindi and Hinglish utterances, on one CPU-only laptop and one Pi 5, recording seconds per photo, JSON validity and field accuracy from Ollama's `total_duration` and `eval_count`.
- `bonsai-2:2b` / `4b` (0.9-1.6 GB, Apache-2.0) and the community `openbmb/minicpm-v4.7:1b` could beat the Pi fallback but have no independent evidence yet.
- Model weights are pulled by the user and never bundled, so each model's licence applies to the user's download; whether the app's documentation should carry licence notices for recommended models is a question for the report writer or a legal check.
