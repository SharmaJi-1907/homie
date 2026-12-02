# Permissively licensed object detection for a "shelf snapshot" feature (state as of 30 November 2026)

Conventions used below. Licence flags: **[AGPL]**, **[GPL]**, **[NC]** = non-commercial or academic-only, **[CUSTOM]** = non-standard licence, **[SHARE-ALIKE]**, **[GATED]** = download needs an approved account, **[ACCOUNT]** / **[API KEY]** / **[NETWORK]** / **[PAID]** = operational constraints. "UNVERIFIED" = could not be confirmed against a primary source in this session. Accuracy and latency numbers are the projects' own unless stated; they use different protocols and are not all mutually comparable. Package versions, wheel sizes, licence files and model-hub metadata were read directly from PyPI, raw GitHub files and the Hugging Face API on 30 Nov 2026.

## 1. RF-DETR: current version, licence split by model size, segmentation variants, COCO accuracy, CPU latency, ONNX export, pip package and install weight

### Takeaway
RF-DETR 1.12.1 (12 Nov 2026) is Apache-2.0 for the code and for the Nano, Small, Medium and Large detection weights, all six segmentation sizes and the keypoint preview; the three smallest (Atto, Femto, Pico) and two largest (XL, 2XL) detection weights are under Roboflow's Platform Model License 1.0, which requires a Roboflow platform plan and is not shippable in an offline MIT app. It is the most accurate permissive real-time detector (48.4 to 56.5 COCO AP), but it is a ViT that costs roughly 0.37 to 0.55 s per image for the Small size on a 4-core x86 CPU, and the official package hard-depends on PyTorch.

### Cited Findings

**Version, cadence, maintenance**
- Latest release is `rfdetr` 1.12.1, uploaded 2026-11-12; licence metadata "Apache License 2.0"; requires Python >= 3.10 — [PyPI rfdetr](https://pypi.org/project/rfdetr/)
- Recent releases (year 2026, inferred from the PyPI date of 1.12.1): 1.12.1 on 12 Nov (batching fix, lower GPU memory for segmentation prediction); 1.12.0 on 06 Nov (one `RFDETRInference` API for native and exported models, static INT8 ONNX export with `calibration_data`, adds `RFDETRAtto`/`RFDETRFemto`/`RFDETRPico` via `rfdetr_plus`, `rfdetr[onnx]` drops `polygraphy` and `onnx_graphsurgeon`); 1.11.0 on 24 Sep (OpenVINO IR, LiteRT and Core AI exports) — [RF-DETR releases](https://github.com/roboflow/rf-detr/releases)
- The repository had 10,194 stars and was last pushed on 2026-11-28; default branch `develop` — [roboflow/rf-detr](https://github.com/roboflow/rf-detr)
- The paper is "RF-DETR: Real-Time Detection Transformer", ICLR 2026, arXiv 2511.09554 — [RF-DETR README](https://github.com/roboflow/rf-detr)

**Exact licence split (code and weights)**
- README, verbatim: "The `rfdetr` package, RF-DETR Nano, Small, Medium and Large detection, every RF-DETR-Seg size (Nano through 2XLarge), and RF-DETR Keypoint are released under the Apache 2.0 license, so they're commercially usable out of the box: you can ship them in closed-source, commercial products, including self-hosted deployments, without paying a license fee or open-sourcing your code." — [RF-DETR README](https://github.com/roboflow/rf-detr)
- README licence table: "RF-DETR Atto, Femto, Pico, XL and 2XL detection (`rfdetr[plus]`), and RF-DETR NAS models" are under the "Roboflow Platform Model License (PML 1.0)": "Commercial use is included when you deploy on Roboflow; commercial self-hosting requires the Enterprise add-on" — [RF-DETR README](https://github.com/roboflow/rf-detr)
- "`pip install rfdetr` gives you only Apache 2.0 RF-DETR code and models ... `pip install "rfdetr[plus]"` adds the Atto, Femto, Pico, XL and 2XL detection models under PML 1.0" — [RF-DETR README](https://github.com/roboflow/rf-detr)
- `rfdetr-plus` 1.3.0 (uploaded 2026-11-18) declares licence expression `LicenseRef-PML-1.0` and depends on `rfdetr>=1.12.0,<2` and `timm` — [PyPI rfdetr-plus](https://pypi.org/project/rfdetr-plus/)
- PML-1.0 text **[CUSTOM] [ACCOUNT]**: "You may only use, reproduce, modify, or distribute the Software if you (and any entity that you represent) have accepted and are complying with the terms (including pricing, usage limits, and other usage metrics) of a separate platform plan, subscription, order form, or other agreement with the Software's provider"; the software "may include license checks, usage tracking, metering, telemetry, reporting, watermarking"; any distribution "must remain subject to, and in compliance with, the Platform Agreement" — [rf-detr_plus LICENSE](https://github.com/roboflow/rf-detr_plus/blob/main/LICENSE)
- Roboflow's licensing page lists the Free tier as "Included" for commercial use on Roboflow Cloud and "Not included" for commercial self-hosted use of PML models; it does not address non-commercial or open-source project use of PML models — [Roboflow licensing](https://roboflow.com/licensing)
- The Hugging Face checkpoints `Roboflow/rf-detr-nano`, `-base`, `-medium`, `-large` are tagged `license:apache-2.0` — [Roboflow/rf-detr-nano](https://huggingface.co/Roboflow/rf-detr-nano)

**Model sizes, accuracy and GPU latency** (COCO val2017, measured in-house by Roboflow with pycocotools; latency on an NVIDIA T4, TensorRT, FP16, batch 1) — [RF-DETR README](https://github.com/roboflow/rf-detr)

| Detection size | Class | COCO AP50:95 | COCO AP50 | T4 latency | Params | Input | Licence |
|---|---|---|---|---|---|---|---|
| Atto | `RFDETRAtto` | 30.5 | 49.4 | 1.0 ms | 7.4 M | 380 | PML 1.0 **[CUSTOM]** |
| Femto | `RFDETRFemto` | 37.8 | 55.9 | 1.4 ms | 7.9 M | 384 | PML 1.0 **[CUSTOM]** |
| Pico | `RFDETRPico` | 41.6 | 60.2 | 1.7 ms | 8.4 M | 560 | PML 1.0 **[CUSTOM]** |
| Nano | `RFDETRNano` | 48.4 | 67.6 | 2.3 ms | 30.5 M | 384 | Apache 2.0 |
| Small | `RFDETRSmall` | 53.0 | 72.1 | 3.5 ms | 32.1 M | 512 | Apache 2.0 |
| Medium | `RFDETRMedium` | 54.7 | 73.6 | 4.4 ms | 33.7 M | 576 | Apache 2.0 |
| Large | `RFDETRLarge` | 56.5 | 75.1 | 6.8 ms | 33.9 M | 704 | Apache 2.0 |
| XLarge | `RFDETRXLarge` | 58.6 | 77.4 | 11.5 ms | 126.4 M | 700 | PML 1.0 **[CUSTOM]** |
| 2XLarge | `RFDETR2XLarge` | 60.1 | 78.5 | 17.2 ms | 126.9 M | 880 | PML 1.0 **[CUSTOM]** |

| Segmentation size (all Apache 2.0) | Class | Mask AP50:95 | T4 latency | Params | Input |
|---|---|---|---|---|---|
| Seg-Nano | `RFDETRSegNano` | 40.3 | 3.4 ms | 33.6 M | 312 |
| Seg-Small | `RFDETRSegSmall` | 43.1 | 4.4 ms | 33.7 M | 384 |
| Seg-Medium | `RFDETRSegMedium` | 45.3 | 5.9 ms | 35.7 M | 432 |
| Seg-Large | `RFDETRSegLarge` | 47.1 | 8.8 ms | 36.2 M | 504 |
| Seg-XLarge | `RFDETRSegXLarge` | 48.8 | 13.5 ms | 38.1 M | 624 |
| Seg-2XLarge | `RFDETRSeg2XLarge` | 49.9 | 21.8 ms | 38.6 M | 768 |

- A keypoint model, `RFDETRKeypointPreview` (COCO person keypoints, 71.8 AP, 40.7 M params, Apache 2.0), also exists — [RF-DETR README](https://github.com/roboflow/rf-detr)
- Architecture: "Built on a DINOv2 vision transformer backbone (a PE-Core-T backbone for Atto, Femto and Pico)" — [RF-DETR README](https://github.com/roboflow/rf-detr)
- Pre-training data is Objects365 (pseudo-labelled with SAM2 masks for the segmentation heads); all detection sizes use 300 object queries (Seg-Nano 100, Seg-Medium 200) — [RF-DETR paper](https://arxiv.org/abs/2511.09554)
- The paper reports Nano at 48.0 AP while the README reports 48.4 for "the latest released checkpoints" (minor conflict between sources) — [RF-DETR paper](https://arxiv.org/abs/2511.09554); [RF-DETR benchmarks page](https://rfdetr.roboflow.com/latest/learn/benchmarks/)
- Checkpoint sizes on Hugging Face (safetensors): nano 122 MB, base 129 MB, medium 135 MB, large 136 MB — [Roboflow/rf-detr-medium](https://huggingface.co/Roboflow/rf-detr-medium)

**CPU latency**
- Official measurement, `RFDETRSmall`, Colab x86-64 host with 4 physical cores (8 logical), rfdetr 1.12.0.dev0, ONNX Runtime 1.22.1, OpenVINO 2026.4.1, end-to-end `predict()`, batch 1: OpenVINO fp32 373.65 ± 61.10 ms (2.7 img/s, 115.0 MB file, 319.7 MB memory); OpenVINO fp16 452.30 ms (58.2 MB); OpenVINO INT8 (static NNCF) 542.10 ms (32.3 MB, 0.4 mAP drop on a 500-image subset); eager PyTorch 401.6 ms; TorchScript 377.9 ms; ONNX Runtime fp32 546.9 ms — [RF-DETR OpenVINO export docs](https://rfdetr.roboflow.com/latest/exports/openvino/)
- Same page: INT8 "was slower on this host", an earlier run on another host showed INT8 matching fp32, and "Batching helps little on this CPU" — [RF-DETR OpenVINO export docs](https://rfdetr.roboflow.com/latest/exports/openvino/)
- ONNX page: INT8 on CPU at batch 1 is "about 1.4x faster than FP32 and about 3x smaller", but cost 2.65 mAP on Nano and 2.67 on Small (500-image COCO subset); only `MatMul` and `Gemm` are quantized; the x86 CPU table was withdrawn because `RFDETRInference`'s ONNX loader was 39% slower than another package on the same runtime — [RF-DETR ONNX export docs](https://rfdetr.roboflow.com/latest/exports/onnx/)
- With a GPU: the ONNX docs' example model under ONNX Runtime's CUDA provider on an NVIDIA L4, FP32, batch 1, takes 8.4 ms end-to-end (119.2 img/s); the page does not name the model size in the extract read — [RF-DETR ONNX export docs](https://rfdetr.roboflow.com/latest/exports/onnx/)
- Community C++/ggml port (`rfdetr.cpp`, Apache-2.0 tag): RF-DETR Nano median 49.6 ms (F16 GGUF, 60.5 MB) and 55.8 ms (F32) at 8 threads on an AMD Ryzen 9 9950X3D — [mudler/rfdetr-cpp-nano](https://huggingface.co/mudler/rfdetr-cpp-nano)
- Community ONNX benchmark, RF-DETR Nano 384x384, described as "an illustrative example": ONNX Runtime CPU 95.0 ms run time (about 10 FPS), CUDA EP 12.5 ms, TensorRT 4.3 ms; the sample system listed is a Ryzen 5 7600 with an RTX 4060 — [RF-DETR-ONNX benchmarks](https://imessam.github.io/RF-DETR-ONNX/benchmarks/)
- Raspberry Pi: Roboflow's own guide says "Expect about 1 frame per second on a Pi 4 and 4 on a Pi 5 with a nano-sized detection model" and "Inference does not use hardware acceleration on the Pi yet"; that deployment path reads `ROBOFLOW_API_KEY` **[API KEY] [ACCOUNT]** — [Deploy RF-DETR to Raspberry Pi](https://roboflow.com/how-to-deploy/deploy-rf-detr-to-raspberry-pi)

**Export and integration**
- Export formats exposed as pip extras: `onnx`, `openvino`, `tflite`, `litert`, `coreml`, `coreai`, `executorch`, `tensorrt` (plus `plus`, `train`, `cli`, `stream`, `lora`) — [PyPI rfdetr](https://pypi.org/project/rfdetr/)
- ONNX export: `model.export(format="onnx")` writes `output/inference_model.onnx`; `quantization="int8", calibration_data=...` writes `inference_model_int8.onnx`; the graph returns raw tensors `dets` (normalized cxcywh) and `labels` (un-activated logits), post-processing is not in the graph — [RF-DETR ONNX export docs](https://rfdetr.roboflow.com/latest/exports/onnx/)
- `RFDETRInference(path)` loads `.pth` checkpoints and exported models and returns `supervision.Detections`; the docs recommend `compile=False` for CPU use — [RF-DETR inference docs](https://rfdetr.roboflow.com/latest/learn/inference/)
- Core runtime dependencies of the wheel: `torch>=2.2.0`, `torchvision>=0.17.0`, `transformers>=5.1.0,<6.0.0`, `supervision>=0.29.0`, `pydantic`, `numpy`, `requests`, `tqdm`, `pyDeprecate` — [PyPI rfdetr](https://pypi.org/project/rfdetr/)
- Install weight: the `rfdetr` wheel is 1.1 MB, but `torch` 2.15.0 wheels are 539.1 MB (Linux x86_64, cp311) and 483.6 MB (Linux aarch64), and on Linux the default wheel declares CUDA packages (`cuda-toolkit`, `nvidia-cudnn-cu13`, `nvidia-nccl-cu13`, `triton`) as dependencies; `transformers` 5.24.1 is 13.6 MB — [PyPI torch](https://pypi.org/project/torch/); [PyPI transformers](https://pypi.org/project/transformers/)
- Pretrained weights are downloaded on first use from `https://repo.roboflow.com/rfdetr/...` with MD5 validation and cached in `~/.cache/roboflow/models` (legacy `~/.roboflow/models`), overridable with `RF_HOME` or `ROBOFLOW_HOME` **[NETWORK] on first run** — [rfdetr model_weights.py](https://github.com/roboflow/rf-detr/blob/develop/src/rfdetr/assets/model_weights.py)
- RF-DETR is also in Hugging Face `transformers` (`AutoModelForObjectDetection.from_pretrained("Roboflow/rf-detr-medium")`, `AutoModelForInstanceSegmentation` for `Roboflow/rf-detr-seg-medium`) — [transformers RF-DETR docs](https://huggingface.co/docs/transformers/main/en/model_doc/rf_detr)
- Pre-exported ONNX files exist: `onnx-community/rfdetr_nano-ONNX` (Apache-2.0 tag; fp32 108 MB, fp16 54 MB, int8 29 MB) and `rfdetr_medium-ONNX` (121 / 61 / 33 MB) — [onnx-community/rfdetr_nano-ONNX](https://huggingface.co/onnx-community/rfdetr_nano-ONNX)

### Inferences
- For an MIT app that must be shippable and offline, only Nano, Small, Medium, Large, the Seg sizes and the keypoint preview are usable. The edge-oriented Atto/Femto/Pico sizes, which would suit a Raspberry Pi best, are exactly the ones behind PML-1.0, so RF-DETR's permissive floor is the 30.5 M-parameter Nano.
- A PyTorch-free deployment is possible but is not what the official package gives you: `rfdetr` always installs `torch`, so the torch-free route is to export ONNX (or OpenVINO IR) once on a development machine, ship the file, and write about 50 lines of pre/post-processing (resize and normalize, per-class sigmoid, threshold, cxcywh to xyxy) against `onnxruntime` or `openvino`.
- On a CPU-only laptop RF-DETR Small is a 2 to 3 images-per-second model and Nano roughly 5 to 20 per second depending on the CPU; for a one-photo "snapshot" job either is fast enough, so latency is not the deciding factor on laptops.
- RF-DETR's shipped weights are COCO-finetuned (80 classes). Whatever its accuracy, it cannot name most household items (see section 5).
- The Objects365 pre-training of the Apache-licensed weights carries the same dataset-terms question that the D-FINE authors flag for their own Objects365 checkpoints (section 3 and 7); Roboflow explicitly licenses the weights as Apache-2.0, which is the strongest statement available.

### Gaps
- No measured Raspberry Pi 5 latency for any RF-DETR size was found; the only figure is Roboflow's rough "about 4 FPS for a nano-sized detection model".
- No official CPU latency for Nano, Medium, Large or the Seg models; the official table covers Small on one Colab host and warns it varies by host.
- Whether `RFDETRInference` can load an ONNX file in an environment without `torch` is not stated in the docs; since `torch` is a hard dependency of the wheel, assume not.
- The legacy `RFDETRBase` checkpoint is still on Hugging Face under Apache-2.0, but whether it remains a supported class in 1.12 was not checked.
- Total installed size of `rfdetr` with a CPU-only PyTorch build was not measured (UNVERIFIED).

## 2. Ultralytics YOLO (v8, 11, 12, YOLO26 and newer): AGPL-3.0 terms and what they require of an MIT-licensed app

### Takeaway
Everything Ultralytics ships (code, pretrained weights, and by its own statement any model trained with its code) is AGPL-3.0 unless you buy an Enterprise licence. Importing the package or shipping its weights would oblige the whole distributed app to be offered under AGPL-3.0, so it cannot be a dependency of an MIT-licensed app.

### Cited Findings
- `ultralytics` 8.4.221 was uploaded on 2026-11-29 with licence metadata "AGPL-3.0"; the repository LICENSE is the GNU Affero General Public License v3 **[AGPL]** — [PyPI ultralytics](https://pypi.org/project/ultralytics/); [Ultralytics LICENSE](https://github.com/ultralytics/ultralytics/blob/main/LICENSE)
- Ultralytics licensing page: "An Enterprise License is required if you want to use Ultralytics YOLO without open-sourcing your entire project." — [Ultralytics licensing](https://www.ultralytics.com/license)
- Same page, on weights: "All Ultralytics YOLO trained models fall under the AGPL-3.0 License by default."; AGPL-3.0 "covers the training code and the models produced by that training code." — [Ultralytics licensing](https://www.ultralytics.com/license)
- Same page, FAQ: you must open-source your entire project under AGPL-3.0 or obtain an Enterprise licence if you use "Ultralytics YOLO code, models, architectures, training pipelines, or trained/fine-tuned models"; it says this applies even when training from scratch, skipping pretrained weights, or using YOLO only internally — [Ultralytics licensing](https://www.ultralytics.com/license)
- Same page: compliance means "publicly releasing the complete corresponding source code for the entire derivative work", which it says includes the larger application, modifications, scripts, configuration files and, where applicable, model weights — [Ultralytics licensing](https://www.ultralytics.com/license)
- Same page: Enterprise-licence triggers include "Any commercial product or service", "Internal business tools or private company applications", "Embedded deployments in hardware, edge devices, robotics, cameras, or appliances" and "SaaS platforms, APIs, or cloud systems that use YOLO behind the scenes"; no prices are shown, licensing is by quote **[PAID]** — [Ultralytics licensing](https://www.ultralytics.com/license)
- README: the Enterprise licence enables integration "into business products and services, including internal tools, automated workflows, and production deployments, bypassing the open-source requirements of AGPL-3.0" — [Ultralytics README](https://github.com/ultralytics/ultralytics)
- FSF position on linking: if a program links to a GPL library, "the work as a whole must be licensed under the GPL"; a permissively licensed module may be added, but if the parts form one larger program "it would have to be licensed as a whole under the GNU GPL" — [GNU GPL FAQ](https://www.gnu.org/licenses/gpl-faq.html#IfLibraryIsGPL)
- FSF on network use: "The GNU Affero GPL requires that modified versions of the software offer all users interacting with it over a computer network" an opportunity to receive the source — [GNU GPL FAQ](https://www.gnu.org/licenses/gpl-faq.html)
- FSF on separation: "pipes, sockets and command-line arguments are communication mechanisms normally used between two separate programs", while modules "designed to run linked together in a shared address space" almost surely form one program; where the line falls "is a legal question, which ultimately judges will decide" — [GNU GPL FAQ](https://www.gnu.org/licenses/gpl-faq.html#MereAggregation)
- Current families: the README presents YOLO26 as the latest available family and labels YOLO27 "Coming Soon", saying its models "are not yet available, and no launch date is set"; the YOLO26 docs link to an "unreleased YOLO27 preview" — [Ultralytics README](https://github.com/ultralytics/ultralytics); [YOLO26 docs](https://docs.ultralytics.com/models/yolo26/)
- YOLO26 (640 px, COCO): n 40.9 mAP / 38.9 ms CPU ONNX / 2.4 M params; s 48.6 / 87.2 ms / 9.5 M; m 53.1 / 220.0 ms / 20.4 M; l 55.0 / 286.2 ms / 24.8 M; x 57.5 / 525.8 ms / 55.7 M; NMS-free end-to-end head, DFL removed; licence on the page is AGPL-3.0 or Enterprise **[AGPL]** — [YOLO26 docs](https://docs.ultralytics.com/models/yolo26/)
- Roboflow's independent re-measurement on COCO val2017: YOLO26-N 40.3, S 47.7, M 52.5, L 54.1, X 56.9; YOLO11-N 37.4, S 44.4, M 48.6, L 49.9, X 50.9 (all AGPL-3.0) — [RF-DETR README](https://github.com/roboflow/rf-detr)
- Other YOLO lineages are also copyleft: YOLOv5 AGPL-3.0, YOLOv10 (THU-MIG) AGPL-3.0, YOLOv12 (sunsmarterjie) AGPL-3.0, YOLOv9 (WongKinYiu) GPL-3.0, YOLOv6 (Meituan) GPL-3.0 **[AGPL] [GPL]** — [yolov5 LICENSE](https://github.com/ultralytics/yolov5/blob/master/LICENSE); [yolov10 LICENSE](https://github.com/THU-MIG/yolov10/blob/main/LICENSE); [yolov12 LICENSE](https://github.com/sunsmarterjie/yolov12/blob/main/LICENSE); [yolov9 LICENSE](https://github.com/WongKinYiu/yolov9/blob/main/LICENSE.md); [YOLOv6 LICENSE](https://github.com/meituan/YOLOv6/blob/main/LICENSE)
- Third parties treat converted Ultralytics weights as AGPL too: Arm's ONNX export of Ultralytics `rtdetr-l` is tagged `license: agpl-3.0` with "Original license AGPL-3.0" — [Arm/rtdetr-l-onnx-raspberry](https://huggingface.co/Arm/rtdetr-l-onnx-raspberry)
- The Ultralytics implementation of RT-DETR ships pretrained weights only for `rtdetr-l` (53.0 AP, 114 FPS on T4) and `rtdetr-x` (54.8 AP, 74 FPS) — [Ultralytics RT-DETR docs](https://docs.ultralytics.com/models/rtdetr/)
- The `ultralytics` wheel's core dependencies include `torch`, `torchvision`, `opencv-python`, `matplotlib`, `polars` and, on Python >= 3.11, `ultralytics-platform>=0.1.102` — [PyPI ultralytics](https://pypi.org/project/ultralytics/)

### Inferences
- Importing `ultralytics` inside the FastAPI backend runs it in the same address space, which is the FSF's clearest case of one combined program. The MIT source files could stay MIT-licensed individually, but the app as distributed would have to be offered as a whole under AGPL-3.0, and because the PWA is used over a network, AGPL section 13's source-offer duty to network users would apply to modified versions. That contradicts the goal of an MIT-licensed app.
- Shipping only the weights (for example a YOLO26 ONNX file run with ONNX Runtime) does not escape this under Ultralytics' own reading, because it claims AGPL-3.0 over the trained models themselves. Whether model weights are copyrightable or derivative works is legally unsettled, but an MIT project should not rest on that argument.
- An optional, user-installed plug-in that talks to Ultralytics in a separate process is the only arguable route, and Ultralytics' "use YOLO behind the scenes" wording shows it would contest it. Not worth the risk when Apache-2.0 detectors now match or beat YOLO26 accuracy (RF-DETR Small 53.0 AP vs YOLO26-M 52.5 in the same measurement).
- The same conclusion covers everything distributed through the `ultralytics` package: its RT-DETR, YOLO-World, YOLOE, SAM wrappers and FastSAM.

### Gaps
- The YOLO26 release date is not stated on the docs page (UNVERIFIED; my recollection of mid-January 2026 was not confirmed in this session).
- Whether YOLO27 has any public weights as of 30 Nov 2026: the README says no; the linked preview page was not read.
- Ultralytics Enterprise pricing is not public.
- No court decision or independent legal analysis on whether AGPL can bind weights trained with AGPL code was found or sought; treat the Ultralytics position as the conservative assumption.

## 3. Other permissive closed-vocabulary detectors: licence of code and weights, accuracy, speed

### Takeaway
D-FINE (Apache-2.0, COCO-only checkpoints from 4 M parameters and 42.8 AP), the original-author RT-DETR family, LW-DETR, DEIM v1 and YOLOX are all Apache-2.0 for code with Apache-tagged weights. Three things that look permissive are not: DEIMv2 is under a custom non-commercial licence (dated 2026), YOLO-NAS weights are non-commercial, and Detectron2's model-zoo weights are CC BY-SA 3.0.

### Cited Findings

**Comparison table** (COCO val2017 AP as reported by each project; GPU latency is T4 TensorRT FP16 unless noted)

| Detector | Code licence | Weights licence | COCO AP (size: AP) | Params | Reported speed | Python route | Sources |
|---|---|---|---|---|---|---|---|
| RF-DETR N/S/M/L | Apache-2.0 | Apache-2.0 | N 48.4, S 53.0, M 54.7, L 56.5 | 30.5 to 33.9 M | 2.3 to 6.8 ms T4; Small 374 to 547 ms on 4-core x86 | `rfdetr`, `transformers`, ONNX/OpenVINO export | [README](https://github.com/roboflow/rf-detr); [OpenVINO docs](https://rfdetr.roboflow.com/latest/exports/openvino/) |
| D-FINE | Apache-2.0 | Apache-2.0 tag on HF; authors flag Objects365 checkpoints | N 42.8, S 48.5, M 52.3, L 54.0, X 55.8 (COCO only); S 50.7, M 55.1, L 57.3, X 59.3 (Objects365+COCO) | 4 / 10 / 19 / 31 / 62 M | 2.12 / 3.49 / 5.62 / 8.07 / 12.89 ms | repo scripts, `transformers` (`ustc-community/dfine-*`), ONNX export script | [D-FINE](https://github.com/Peterande/D-FINE); [HF dfine-nano-coco](https://huggingface.co/ustc-community/dfine-nano-coco) |
| DEIM (v1) | Apache-2.0 | not stated separately | D-FINE-based N 43.0, S 49.0, M 52.7, L 54.7, X 56.5; RT-DETRv2-based S 49.0 to X 55.5 | 4 to 62 M | same as D-FINE | repo scripts | [DEIM](https://github.com/Intellindust-AI-Lab/DEIM) |
| DEIMv2 | "DEIMv2 License" **[CUSTOM] [NC]** | same licence **[NC]** | Atto 23.8, Femto 31.0, Pico 38.5, N 43.0, S 50.9, M 53.0, L 56.0, X 57.8 | 0.5 / 1.0 / 1.5 / 3.6 / 9.7 / 18.1 / 32.2 / 50.3 M | 1.10 to 13.75 ms (hardware not stated in README) | repo scripts | [DEIMv2](https://github.com/Intellindust-AI-Lab/DEIMv2); [LICENSE.md](https://github.com/Intellindust-AI-Lab/DEIMv2/blob/main/LICENSE.md) |
| RT-DETR / RT-DETRv2 (original authors) | Apache-2.0 | Apache-2.0 tag on HF | R18 46.5, R34 48.9, R50 53.1, R101 54.3; v2 S 48.1, M 49.9 / 51.9, L 53.4, X 54.3 | 20 / 31 / 42 / 76 M | 217 / 161 / 108 / 74 FPS | repo, `transformers` (`PekingU/rtdetr_*`) | [RT-DETR](https://github.com/lyuwenyu/RT-DETR); [HF rtdetr_r18vd](https://huggingface.co/PekingU/rtdetr_r18vd) |
| RT-DETRv4 | Apache-2.0 | not stated; distilled from a DINOv3 teacher | S 49.8, M 53.7, L 55.4, X 57.0 | not listed | 3.66 / 5.91 / 8.07 / 12.90 ms | repo scripts, ONNX export | [RT-DETRv4](https://github.com/RT-DETRs/RT-DETRv4) |
| RT-DETR (Ultralytics build) | AGPL-3.0 **[AGPL]** | AGPL-3.0 **[AGPL]** | L 53.0, X 54.8 | n/a | 114 / 74 FPS | `ultralytics` | [Ultralytics RT-DETR](https://docs.ultralytics.com/models/rtdetr/) |
| LW-DETR | Apache-2.0 | Apache-2.0 tag on HF | tiny 42.6, small 48.0, medium 52.5, large 56.1, xlarge 58.3 | 12.1 / 14.6 / 28.2 / 46.8 / 118.0 M | 2.0 / 2.9 / 5.6 / 8.8 / 19.1 ms (hardware not stated in README) | repo, `transformers` (`AnnaZhang/lwdetr_*`) | [LW-DETR](https://github.com/Atten4Vis/LW-DETR); [HF xbsu/LW-DETR](https://huggingface.co/xbsu/LW-DETR) |
| YOLOX | Apache-2.0 | not stated separately; HF conversions tagged Apache-2.0 | Nano 25.8, Tiny 32.8 (416 px); S 40.5, M 46.9, L 49.7, X 51.1 (640 px) | 0.91 / 5.06 / 9.0 / 25.3 / 54.2 / 99.1 M | S 9.8 ms, M 12.3, L 14.5, X 17.3 ms on a V100 | source install; ONNX Runtime, OpenVINO, ncnn, TensorRT demos | [YOLOX](https://github.com/Megvii-BaseDetection/YOLOX); [OpenVINO/yolox_s-int8-ov](https://huggingface.co/OpenVINO/yolox_s-int8-ov) |
| YOLO-NAS | Apache-2.0 (super-gradients) | "YOLO-NAS License" **[CUSTOM] [NC]** | not re-checked | n/a | n/a | `super-gradients` (unmaintained) | [LICENSE.YOLONAS.md](https://github.com/Deci-AI/super-gradients/blob/master/LICENSE.YOLONAS.md) |
| torchvision detection | BSD-3-Clause | "may have their own licenses" (dataset-derived) | Faster R-CNN R50-FPN v2 46.7; RetinaNet v2 41.5; FCOS 39.2; Faster R-CNN MobileNetV3-320 22.8; SSDLite320 21.3 | 43.7 / 38.2 / 32.3 / 19.4 / 3.4 M | GFLOPS 280.4 / 152.2 / 128.2 / 0.72 / 0.58 | `torchvision.models.detection` | [torchvision models](https://docs.pytorch.org/vision/stable/models.html) |
| MediaPipe Object Detector | Apache-2.0 | UNVERIFIED | EfficientDet-Lite0 26.56 (per Hailo zoo, 320 px) | n/a | Pixel 6 CPU: Lite0 int8 29.31 ms, float32 61.30 ms; Lite2 int8 70.91 ms; SSD MobileNetV2 36.30 ms | `mediapipe` (LiteRT under the hood) | [MediaPipe object detector](https://developers.google.com/edge/mediapipe/solutions/vision/object_detector); [Hailo zoo](https://github.com/hailo-ai/hailo_model_zoo/blob/v2.17/docs/public_models/HAILO8L/HAILO8L_object_detection.rst) |
| Detectron2 | Apache-2.0 | CC BY-SA 3.0 **[SHARE-ALIKE]** | not re-checked | n/a | n/a | source build (not on PyPI) | [MODEL_ZOO.md](https://github.com/facebookresearch/detectron2/blob/main/MODEL_ZOO.md) |
| YOLOv9 / YOLOv7 MIT re-implementation | MIT | UNVERIFIED | not re-checked | n/a | n/a | `pip install git+...` | [MultimediaTechLab/YOLO](https://github.com/MultimediaTechLab/YOLO) |

**Details behind the table**
- D-FINE: checkpoints are on GitHub Releases; latency measured on one T4, batch 1, FP16, TensorRT 10.4.0; ONNX export via `tools/deployment/export_onnx.py`, ONNX Runtime inference via `tools/inference/onnx_inf.py`; last update entry 2024.11.07 — [D-FINE README](https://github.com/Peterande/D-FINE)
- D-FINE README, verbatim: "License note: Checkpoints trained or pretrained on Objects365 (*_obj365, *_obj2coco) may be subject to the Objects365 dataset terms and should not be assumed to be commercially cleared under the D-FINE license." — [D-FINE README](https://github.com/Peterande/D-FINE)
- D-FINE on Hugging Face (Apache-2.0 tag): nano 15 MB, small 41 MB, medium 79 MB, large 126 MB safetensors; an ONNX conversion of D-FINE-S is 42 MB fp32 and 11 MB quantized — [ustc-community/dfine-small-coco](https://huggingface.co/ustc-community/dfine-small-coco); [onnx-community/dfine_s_coco-ONNX](https://huggingface.co/onnx-community/dfine_s_coco-ONNX)
- DEIMv2 licence, verbatim: "Commercial Use of the DEIMv2 Materials is **not permitted** under this License."; "Model Weights may be downloaded, evaluated, fine-tuned, modified, and redistributed solely for Non-Commercial Purposes."; the file is headed "Copyright (c) 2026 INTELLINDUST INFORMATION TECHNOLOGY (SHENZHEN) CO., LTD." and says DEIMv2 "may use materials from projects such as D-FINE, DEIM, DINOv3" that stay under their own terms **[NC]** — [DEIMv2 LICENSE.md](https://github.com/Intellindust-AI-Lab/DEIMv2/blob/main/LICENSE.md)
- DEIMv2 backbones: Atto to N use HGNetv2; S and M use ViT-Tiny variants distilled from DINOv3-S; L and X use DINOv3-S / S+ directly — [DEIMv2 README](https://github.com/Intellindust-AI-Lab/DEIMv2)
- Conflict: third-party Hugging Face conversions of DEIMv2 (for example `harshaljanjani/DEIMv2_DINOv3_S_COCO_Transformers`) are tagged `apache-2.0`, while the official `Intellindust/DEIMv2_*` repos carry no licence tag and the upstream repository is non-commercial — [HF DEIMv2 search](https://huggingface.co/models?search=deimv2); [DEIMv2 LICENSE.md](https://github.com/Intellindust-AI-Lab/DEIMv2/blob/main/LICENSE.md)
- DINOv3 itself is under a custom "DINOv3 License" (last updated 19 Aug 2025) that requires passing the agreement on with any redistribution and bars ITAR, military, nuclear and weapons uses; its Hugging Face weights are gated with manual approval **[CUSTOM] [GATED]** — [DINOv3 LICENSE](https://github.com/facebookresearch/dinov3/blob/main/LICENSE.md); [facebook/dinov3-vits16-pretrain-lvd1689m](https://huggingface.co/facebook/dinov3-vits16-pretrain-lvd1689m)
- RT-DETR: original-author repo holds RT-DETR and RT-DETRv2 in PyTorch and Paddle; RT-DETRv4 lives at RT-DETRs/RT-DETRv4 (code released 2025-11-17, accepted to ECCV 2026) and distils from DINOv3 ViT-B/16-LVD-1689M; RT-DETRv3 is at clxia12/RT-DETRv3; all three repositories carry an Apache-2.0 LICENSE file — [RT-DETR](https://github.com/lyuwenyu/RT-DETR); [RT-DETRv4](https://github.com/RT-DETRs/RT-DETRv4); [RT-DETRv3 LICENSE](https://github.com/clxia12/RT-DETRv3/blob/main/LICENSE)
- RT-DETR checkpoints on Hugging Face (Apache-2.0 tag): `rtdetr_r18vd` and `rtdetr_v2_r18vd` 81 MB, `rtdetr_r50vd` and `rtdetr_v2_r50vd` 172 MB — [PekingU/rtdetr_v2_r18vd](https://huggingface.co/PekingU/rtdetr_v2_r18vd)
- RT-DETR-class cost on a Raspberry Pi 5 (Ultralytics `rtdetr-l`, ONNX Runtime 1.27.0, 4x Cortex-A76): FP32 p50 latency 1782 ms and 540 MB peak memory; Arm's mixed INT8 version 673 ms, 390 MB, 50.75 mAP — [Arm/rtdetr-l-onnx-raspberry](https://huggingface.co/Arm/rtdetr-l-onnx-raspberry)
- LW-DETR: ViT backbones are pretrained on Objects365, then the detector is pretrained on Objects365 before COCO fine-tuning; ONNX export supported — [LW-DETR README](https://github.com/Atten4Vis/LW-DETR)
- YOLOX: the PyPI package `yolox` is at 0.3.0, uploaded 2022-04-22; the README documents deployment with MegEngine, ONNX Runtime, TensorRT, ncnn and OpenVINO — [PyPI yolox](https://pypi.org/project/yolox/); [YOLOX README](https://github.com/Megvii-BaseDetection/YOLOX)
- YOLO-NAS weights licence: "you may not use the Software for any commercial use" and may not "resell, lease, sublicense or distribute the Software to any person" without Deci's consent; `super-gradients` last released 3.7.1 on 2024-04-08 and pins `numpy<=1.23`, `onnxruntime==1.15.0`, `onnx==1.15.0` **[NC]** — [LICENSE.YOLONAS.md](https://github.com/Deci-AI/super-gradients/blob/master/LICENSE.YOLONAS.md); [PyPI super-gradients](https://pypi.org/project/super-gradients/)
- Conflict: Roboflow's licensing page lists YOLO-NAS among Apache 2.0 models, which contradicts Deci's own weights licence — [Roboflow licensing](https://roboflow.com/licensing); [LICENSE.YOLONAS.md](https://github.com/Deci-AI/super-gradients/blob/master/LICENSE.YOLONAS.md)
- torchvision: pre-trained weights "may have their own licenses or terms and conditions derived from the dataset used for training" and "It is your responsibility to determine whether you have permission to use the models for your use case." — [torchvision models](https://docs.pytorch.org/vision/stable/models.html)
- MediaPipe: three models, EfficientDet-Lite0 (320x320; int8, float16, float32; recommended), EfficientDet-Lite2 (448x448) and SSD MobileNetV2 (256x256), all trained on COCO's 80 labels; `mediapipe` 1.2.3 (2026-11-11, Apache 2.0) ships Linux aarch64 and x86_64 wheels of about 41 to 43 MB — [MediaPipe object detector](https://developers.google.com/edge/mediapipe/solutions/vision/object_detector); [PyPI mediapipe](https://pypi.org/project/mediapipe/)
- Detectron2 MODEL_ZOO: "All models available for download through this document are licensed under the Creative Commons Attribution-ShareAlike 3.0 license."; `detectron2` is not on PyPI — [MODEL_ZOO.md](https://github.com/facebookresearch/detectron2/blob/main/MODEL_ZOO.md)
- Other Apache-2.0 code bases whose licence files were checked: MMDetection (RTMDet), PaddleDetection (PP-YOLOE, PicoDet), NanoDet, DAMO-YOLO; note MMYOLO is GPL-3.0 **[GPL]** — [mmdetection LICENSE](https://github.com/open-mmlab/mmdetection/blob/main/LICENSE); [PaddleDetection LICENSE](https://github.com/PaddlePaddle/PaddleDetection/blob/master/LICENSE); [nanodet LICENSE](https://github.com/RangiLyu/nanodet/blob/main/LICENSE); [DAMO-YOLO LICENSE](https://github.com/tinyvision/DAMO-YOLO/blob/master/LICENSE); [mmyolo LICENSE](https://github.com/open-mmlab/mmyolo/blob/main/LICENSE)
- Roboflow's like-for-like COCO re-measurement of permissive rivals: D-FINE-N 42.7, S 50.6, M 55.0, L 57.2, X 59.3; LW-DETR-T 42.9, S 48.0, M 52.6, L 56.1, X 58.3 — [RF-DETR README](https://github.com/roboflow/rf-detr)

### Inferences
- If dataset provenance matters as much as the licence text, the cleanest permissive weights are D-FINE's and YOLOX's COCO-only checkpoints (no Objects365 stage). D-FINE-N (4 M parameters, 42.8 AP, 15 MB) is the best accuracy-per-megabyte permissive option found; RF-DETR Nano is more accurate (48.4 AP) but eight times larger.
- DEIMv2 would have been the natural edge pick (0.5 to 3.6 M parameters) but is ruled out by its 2026 non-commercial licence. DEIM v1 remains Apache-2.0 and gives D-FINE-size models with about 0.2 to 0.7 AP more.
- RT-DETRv4's code is Apache-2.0, but its weights are distilled from a DINOv3 teacher under a custom licence; whether the teacher's terms reach the student is unclear, so treat it as lower priority than D-FINE, DEIM v1 or RF-DETR.
- torchvision and MediaPipe are the lowest-effort integrations (one pip package, stable APIs), but at 21 to 27 AP for the mobile-class models they are far behind D-FINE-N at similar or smaller size.
- All of the above are COCO-80 (or Objects365-365) classifiers. None answers the "every item in a cupboard" requirement by itself.

### Gaps
- No CPU or Raspberry Pi latency from maintainers was found for D-FINE, DEIM, LW-DETR, RT-DETRv2 or YOLOX; only GPU numbers are published. The RT-DETR-L Pi 5 figure above is for the Ultralytics build.
- Whether DEIMv2 code or weights were ever published under Apache-2.0 before the 2026 licence file (UNVERIFIED); the update log does not record a licence change.
- Licence of the MediaPipe EfficientDet-Lite and SSD MobileNetV2 weight files (UNVERIFIED; the solution page has no licence statement).
- Weights licence for the MIT re-implementation of YOLOv9/YOLOv7 (UNVERIFIED; the README only says the implementation is MIT).
- Accuracy of RTMDet, PP-YOLOE+, PicoDet, NanoDet-Plus and DAMO-YOLO was not re-checked; only their code licences were verified.

## 4. Open-vocabulary detectors and segment-everything models: licence of code and weights, size, CPU feasibility

### Takeaway
Five open-vocabulary options are permissive for both code and weights: OWLv2 / OWL-ViT, Grounding DINO, MM Grounding DINO and LLMDet (all Apache-2.0) and Florence-2 (MIT); SAM 2 (Apache-2.0) is the permissive segment-everything option. YOLO-World (GPL-3.0), YOLOE (AGPL-3.0) and SAM 3 (custom SAM License, gated, GPU-only) are out. The permissive models are 460 MB to 1.75 GB and take seconds per image on CPU: Grounding DINO measured 1.5 to 7.6 s on Intel desktop CPUs.

### Cited Findings

| Model | Code licence | Weights licence | Zero-shot accuracy (as reported) | Weights size | Python route | Sources |
|---|---|---|---|---|---|---|
| OWLv2 (B/16, L/14) | Apache-2.0 | Apache-2.0 (stated by authors) | LVIS AP / APrare: B/16 self-trained 26.5 / 29.5; B/16 ensemble 43.9 / 40.5; L/14 ensemble 44.6 / 42.6; L/14 ST+FT 48.8 / 44.0 | base 620 MB, large 1751 MB | `transformers` zero-shot-object-detection | [OWL-ViT/OWLv2 README](https://github.com/google-research/scenic/tree/main/scenic/projects/owl_vit); [HF owlv2-base](https://huggingface.co/google/owlv2-base-patch16-ensemble) |
| OWL-ViT B/32 | Apache-2.0 | Apache-2.0 | not re-checked | 613 MB | `transformers` | [HF owlvit-base-patch32](https://huggingface.co/google/owlvit-base-patch32) |
| Grounding DINO (Swin-T, Swin-B) | Apache-2.0 | Apache-2.0 tag | COCO zero-shot 48.4 (Swin-T); LVIS minival 28.8 | tiny 689 MB, base 933 MB | `transformers`, original repo | [GroundingDINO](https://github.com/IDEA-Research/GroundingDINO); [LVIS figure from MM-GDINO README](https://github.com/open-mmlab/mmdetection/tree/main/configs/mm_grounding_dino); [HF grounding-dino-tiny](https://huggingface.co/IDEA-Research/grounding-dino-tiny) |
| MM Grounding DINO | Apache-2.0 (MMDetection) | Apache-2.0 tag | Tiny (O365, GoldG, GRIT, V3Det): COCO 50.4, LVIS minival 41.4, LVIS val 31.9; Large COCO 53.0 | tiny 692 MB, base 936 MB, large 1376 MB | `transformers`, MMDetection | [MM-GDINO README](https://github.com/open-mmlab/mmdetection/tree/main/configs/mm_grounding_dino); [HF mm_grounding_dino_tiny](https://huggingface.co/openmmlab-community/mm_grounding_dino_tiny_o365v1_goldg_v3det) |
| LLMDet | Apache-2.0 | Apache-2.0 tag | LVIS minival AP: Swin-T 44.7, Swin-B 48.3, Swin-L 51.1; LVIS val 34.9 / 38.5 / 42.0 | tiny 692 MB, base 936 MB, large 1376 MB | `transformers` (since 4.55.0) | [LLMDet](https://github.com/iSEE-Laboratory/LLMDet); [HF llmdet_tiny](https://huggingface.co/iSEE-Laboratory/llmdet_tiny) |
| OmDet-Turbo (Swin-T) | Apache-2.0 | Apache-2.0 tag | not re-checked | 462 MB | `transformers` | [OmDet LICENSE](https://github.com/om-ai-lab/OmDet/blob/main/LICENSE); [HF omdet-turbo](https://huggingface.co/omlab/omdet-turbo-swin-tiny-hf) |
| Florence-2 (base 0.23 B, large 0.77 B) | MIT tag | MIT tag | COCO zero-shot det mAP 34.7 (base), 37.5 (large); fine-tuned 41.4 / 43.4 | base 463 MB, large 1554 MB | `transformers` (native `florence2`), tasks `<OD>`, `<DENSE_REGION_CAPTION>` | [HF Florence-2-base](https://huggingface.co/microsoft/Florence-2-base) |
| YOLO-World | GPL-3.0 **[GPL]** | GPL-3.0 tag **[GPL]** | L at 640: LVIS AP 26.8, LVIS-mini 33.8, COCO 44.9 | largest checkpoints 546 to 684 MB | MMYOLO-based repo | [YOLO-World](https://github.com/AILab-CVC/YOLO-World); [HF YOLO-World](https://huggingface.co/wondervictor/YOLO-World) |
| YOLOE | AGPL-3.0 **[AGPL]** | AGPL-3.0 tag **[AGPL]** | LVIS minival fixed AP: v8-L 35.9 text / 34.2 visual, 27.2 prompt-free; YOLOE-26x 40.6 text | L-size checkpoints 67 to 107 MB | `ultralytics` | [YOLOE](https://github.com/THU-MIG/yoloe); [HF yoloe](https://huggingface.co/jameslahm/yoloe); [YOLO26 docs](https://docs.ultralytics.com/models/yolo26/) |
| SAM 2 / 2.1 | Apache-2.0 | Apache-2.0 | class-agnostic masks (no labels) | tiny 156 MB (38.9 M params), small 184 MB, base+ 323 MB, large 898 MB | `sam2`, `transformers` | [SAM 2](https://github.com/facebookresearch/sam2); [HF sam2.1-hiera-tiny](https://huggingface.co/facebook/sam2.1-hiera-tiny) |
| SAM 3 / 3.1 | "SAM License" **[CUSTOM]** | same, **[GATED]** | LVIS box AP 53.6, COCO 56.4, SA-Co/Gold box cgF1 55.7 | 3.44 GB (848 M params) | `sam3` (needs CUDA) | [SAM 3](https://github.com/facebookresearch/sam3); [HF sam3](https://huggingface.co/facebook/sam3) |
| Rex-Omni | "IDEA License 1.0" **[CUSTOM]** on a Qwen Research-licensed base **[NC]** | same | see section 5 | 8.1 GB | `transformers` | [Rex-Omni](https://github.com/IDEA-Research/Rex-Omni) |

**Licence details**
- OWL-ViT/OWLv2: "Both the code and the model checkpoints are licensed under the Apache 2.0 license" — [OWL-ViT/OWLv2 README](https://github.com/google-research/scenic/tree/main/scenic/projects/owl_vit)
- LLMDet: "LLMDet is released under the Apache 2.0 license"; it is fine-tuned from MM Grounding DINO checkpoints and "merged into official `transformers==4.55.0`" on 2025-08-06 — [LLMDet README](https://github.com/iSEE-Laboratory/LLMDet)
- YOLO-World: "YOLO-World is under the GPL-v3 Licence and is supported for commercial usage. If you need a commercial license for YOLO-World, please feel free to contact us." **[GPL]** — [YOLO-World README](https://github.com/AILab-CVC/YOLO-World)
- SAM 3: licence text allows use, modification and redistribution only "under the terms of this Agreement", forbids uses "related to military or warfare purposes, nuclear industries or applications, espionage, or the development or use of guns or illegal weapons", and lets Meta modify the agreement; the README requires users to "request access to the checkpoints" on Hugging Face and lists "Python 3.12 or higher" and a "CUDA-compatible GPU with CUDA 12.6 or higher" as prerequisites; SAM 3.1 was released 2026-03-27 **[CUSTOM] [GATED] [ACCOUNT]** — [SAM 3 LICENSE](https://github.com/facebookresearch/sam3/blob/main/LICENSE); [SAM 3 README](https://github.com/facebookresearch/sam3)
- SAM 2: "The SAM 2 model checkpoints, SAM 2 demo code (front-end and back-end), and SAM 2 training code are licensed under Apache 2.0"; "SAM 2 also supports automatic mask generation on images just like SAM" — [SAM 2 README](https://github.com/facebookresearch/sam2)
- Lighter SAM-style models: MobileSAM and EfficientSAM repositories are Apache-2.0; FastSAM is AGPL-3.0 **[AGPL]** — [MobileSAM LICENSE](https://github.com/ChaoningZhang/MobileSAM/blob/master/LICENSE); [EfficientSAM LICENSE](https://github.com/yformer/EfficientSAM/blob/main/LICENSE); [FastSAM LICENSE](https://github.com/CASIA-IVA-Lab/FastSAM/blob/main/LICENSE)
- Grounding DINO 1.5 (Pro 55.7 AP on LVIS-minival zero-shot; Edge 36.2 AP at 75.2 FPS with TensorRT) says only that "Model examples and demos with API will be released" **[NETWORK] [API KEY]** — [Grounding DINO 1.5 abstract](https://arxiv.org/abs/2405.10300)
- Rex-Omni "is licensed under the IDEA License 1.0" and "is based on Qwen, which is licensed under the Qwen RESEARCH LICENSE AGREEMENT" **[CUSTOM] [NC]** — [Rex-Omni README](https://github.com/IDEA-Research/Rex-Omni)

**Architecture facts that drive CPU cost**
- OWLv2 base processes a 960x960 image with 16-pixel patches and returns `objectness_logits` in addition to text-matched boxes; text embeddings come from a separate text model; it also supports one-shot image-guided detection — [owlv2 preprocessor config](https://huggingface.co/google/owlv2-base-patch16-ensemble/blob/main/preprocessor_config.json); [transformers OWLv2 docs](https://huggingface.co/docs/transformers/main/en/model_doc/owlv2)
- Grounding DINO tiny and LLMDet tiny both use 900 queries and a 256-token text limit (`max_text_len: 256`); LLMDet's LVIS results use a "chunk size" for categories — [grounding-dino-tiny config](https://huggingface.co/IDEA-Research/grounding-dino-tiny/blob/main/config.json); [llmdet_tiny config](https://huggingface.co/iSEE-Laboratory/llmdet_tiny/blob/main/config.json); [LLMDet README](https://github.com/iSEE-Laboratory/LLMDet)
- Grounding DINO has supported CPU-only mode since 2023-03-27 — [GroundingDINO README](https://github.com/IDEA-Research/GroundingDINO)

**Measured speed**
- Grounding DINO (variant not specified, 1200x800 input, network inference only, FP32) on CPUs: Intel Core i7-6700: PyTorch 7560 ms, ONNX Runtime 11373 ms, OpenVINO 6660 ms; Xeon E5-1650 v4: 3044 / 5330 / 2920 ms; Core i9-9820X: 2450 / 3388 / 1479 ms; Jetson AGX Orin CPU (Cortex-A78AE): 24964 / 13580 / 102720 ms — [Benchmarking Edge Inference Strategies (arXiv 2607.11356)](https://arxiv.org/abs/2607.11356)
- Same paper, GPUs: Grounding DINO in PyTorch takes 549.67 ms on a GTX 1650, 133.5 ms on an RTX 2080 Ti and 1290.8 ms on a Jetson AGX Orin GPU; TensorRT "does not outperform plain PyTorch for the transformer-based model" — [arXiv 2607.11356](https://arxiv.org/abs/2607.11356)
- Grounding DINO Tiny: 309.9 ms versus 15.6 ms for RF-DETR 2XL in the RF-DETR paper's table (about 20x); 324 ms in a separate 2026 paper's RTX 2080 Ti setup — [RF-DETR paper](https://arxiv.org/abs/2511.09554); [DetRefiner (arXiv 2605.10190)](https://arxiv.org/abs/2605.10190)
- OWLv2 vs OWL-ViT: a Hugging Face forum report (hardware not stated) timed `owlv2-base-patch16-ensemble` at about 3 min 3 s for 440 tiles versus 25.6 s for `owlvit-base-patch32`, roughly 7x slower — [HF forum thread](https://discuss.huggingface.co/t/owlv2-significantly-slower-than-owlvit/73223)
- Florence-2: Roboflow's write-up says inference takes about 1 second per image on an NVIDIA T4 and "several seconds" on CPU (from a search-result summary of the page, not read in full) — [Roboflow Florence-2 blog](https://blog.roboflow.com/florence-2/)
- ONNX conversions exist for torch-free use: OWLv2 base (614 MB fp32, 163 MB quantized), Grounding DINO tiny (719 MB fp32, 204 MB quantized), Florence-2 base (multi-file encoder/decoder) — [onnx-community/owlv2-base-patch16-ensemble-ONNX](https://huggingface.co/onnx-community/owlv2-base-patch16-ensemble-ONNX); [onnx-community/grounding-dino-tiny-ONNX](https://huggingface.co/onnx-community/grounding-dino-tiny-ONNX); [onnx-community/Florence-2-base](https://huggingface.co/onnx-community/Florence-2-base)

### Inferences
- On a CPU-only laptop a permissive open-vocabulary detector is a "several seconds per photo" tool, acceptable for a queued snapshot job but not for live preview. On a Raspberry Pi 5 (four Cortex-A76 cores; the Cortex-A78AE CPU of a Jetson AGX Orin took 13.6 to 25 s) expect tens of seconds per image for Grounding DINO-class models; it should be opt-in there, if offered at all.
- OWLv2 is the better architectural fit for a large fixed household vocabulary on CPU: image and text are encoded separately, so label embeddings can be computed once and cached and the image is encoded once regardless of how many labels are checked, and its objectness scores allow prompt-free proposals. Grounding DINO-family models fuse text into the image encoder with a 256-token prompt limit, so a vocabulary of several hundred nouns needs several full forward passes.
- LLMDet-tiny and MM Grounding DINO-tiny report higher zero-shot LVIS numbers than Grounding DINO-tiny at the same size, so they are the better pick inside that family when the prompt list is short (for example labels proposed by the vision LLM).
- Florence-2-base is the smallest permissive model that outputs boxes with names without any prompt list (MIT, 463 MB), but it is generative, so latency grows with the number of objects, and its zero-shot detection accuracy (34.7 COCO mAP) is the lowest in the table.
- SAM 2's automatic mask generator yields unlabeled masks, so it only helps as the "class-agnostic proposals" half of a two-stage design (section 5), and it prompts the mask decoder over a point grid, which is heavy on CPU.
- A modest GPU changes the picture: about 0.55 s for Grounding DINO on a GTX 1650 versus 2.4 to 7.6 s on desktop CPUs, and about 12 ms versus 95 ms for RF-DETR Nano under ONNX Runtime. With any CUDA GPU, open-vocabulary detection becomes interactive.

### Gaps
- No primary CPU or Raspberry Pi latency for OWLv2, LLMDet, MM Grounding DINO, Florence-2 or SAM 2 automatic mask generation was found; the OWLv2 and Florence-2 figures above are indirect or anecdotal.
- The licences of the grounding datasets behind the Apache-tagged weights (Objects365, GoldG, GRIT, V3Det, Cap4M, FLD-5B, WebLI pseudo-labels) were not individually checked; Objects365 is discussed in section 7.
- The `onnx-community` OWLv2 export carries no licence tag; exporting from the Google checkpoint keeps provenance clear.
- SAM 3 and SAM 3.1 CPU inference was not investigated because the licence and gating already exclude them.
- Moondream (Apache-2.0 tag on `vikhyatk/moondream2`, 3.86 GB) and other VLMs with native detection outputs were not evaluated here.

## 5. COCO has only 80 classes: open-vocabulary detector, class-agnostic detector plus CLIP on crops, or a vision LLM?

### Takeaway
The published evidence points to a split of labour, not a single winner: specialist open-vocabulary detectors localise and enumerate objects better than general vision LLMs, especially in dense scenes, while vision LLMs recognise long-tail categories at least as well; classifying crops with CLIP works for rare categories but is slow and scores boxes poorly. No benchmark on household shelves or cupboards was found, so the choice should be confirmed on a small in-house photo set.

### Cited Findings

**Open-vocabulary detectors vs vision LLMs**
- RF100-VL (100 datasets, NeurIPS 2025 Datasets and Benchmarks) zero-shot mAP averaged over all datasets: GroundingDINO 15.7, OWLv2 13.6, MQ-GLIP-Text 12.2, Detic 9.5, Gemini 2.5 Pro 11.6 (class names only) and 4.5 (instructions only), Qwen2.5-VL 72B 5.6 (class names) and 7.6 (instructions) — [Roboflow100-VL paper](https://arxiv.org/abs/2505.20612)
- Same paper: "open-vocabulary object detectors like Detic, GroundingDINO, OWLv2, and MQ-GLIP consistently outperform MLLMs"; and "fine-tuning GroundingDINO achieves the best few-shot performance, significantly outperforming all YOLO variants" — [Roboflow100-VL paper](https://arxiv.org/abs/2505.20612)
- SAM 3 authors' image benchmark, box detection: LVIS cgF1 Gemini 2.5 16.1, OWLv2 30.2, SAM 3 40.6; SA-Co/Gold cgF1 Gemini 2.5 14.4, DINO-X 22.5, OWLv2 24.5, SAM 3 55.7, human 74.0 (OWLv2 is marked as partially trained on LVIS) — [SAM 3 README](https://github.com/facebookresearch/sam3)
- Rex-Omni paper, dense scenes (F1 at IoU 0.5): on Dense200, Grounding DINO Swin-T 36.9, Qwen2.5-VL-3B 0.8, Qwen2.5-VL-7B 1.1, SEED1.5-VL 76.9, Rex-Omni 78.4; on VisDrone, Grounding DINO-T 55.2, Qwen2.5-VL-3B 31.5, Qwen2.5-VL-7B 34.5 — [Rex-Omni paper](https://arxiv.org/abs/2510.12798)
- Same paper, common and long-tail categories (F1 at IoU 0.5 / F1 at mIoU): COCO: Grounding DINO-T 69.8 / 56.6, Qwen2.5-VL-3B 64.7 / 47.6, Qwen2.5-VL-7B 64.0 / 45.7, closed-set DINO-R50 trained on COCO 68.8 / 55.6; LVIS: Grounding DINO-T 47.7 / 38.8, Qwen2.5-VL-3B 55.8 / 40.3, Qwen2.5-VL-7B 57.7 / 40.2 — [Rex-Omni paper](https://arxiv.org/abs/2510.12798)
- Same paper on failure modes: MLLM-based detection faces "challenges like low recall rate, duplicate predictions, coordinate misalignment"; in dense scenes MLLMs "often suffer from issues such as duplicate predictions and coordinate offsets" — [Rex-Omni paper](https://arxiv.org/abs/2510.12798)
- A frontier-scale VLM can detect well: the Qwen3-VL technical report gives 48.6 mAP on ODinW-13 for the 235B flagship, computed with all confidence scores set to 1.0 (from a search-result summary of the report) — [Qwen3-VL technical report](https://arxiv.org/abs/2511.21631)

**Class-agnostic proposals plus CLIP classification of crops**
- ViLD (LVIS, mask AP, ResNet-50 proposals + CLIP ViT-B/32): "CLIP on cropped regions" reaches APr 18.9, APc 18.8, APf 16.0, AP 17.7, versus a supervised detector's 4.1 / 23.5 / 33.2 / 23.9 and ViLD's 16.1 / 20.0 / 28.3 / 22.5 — [ViLD paper](https://arxiv.org/abs/2104.13921)
- Same paper: "This approach is very slow for inference, because it feeds object proposals one-by-one into the classification model" ("runtime is 630x of Mask R-CNN style"), and CLIP "tends to output confidence scores regardless of the localization quality" — [ViLD paper](https://arxiv.org/abs/2104.13921)
- Open-Vocabulary SAM reports "significantly outperforming the naive baselines of simply combining SAM and CLIP" — [Open-Vocabulary SAM abstract](https://arxiv.org/abs/2401.02955)
- Building blocks for this route are permissive except one: OpenCLIP is MIT, `google/siglip2-base-patch16-224` is Apache-2.0 (1.5 GB), while Apple's MobileCLIP weights are under the `apple-amlr` licence **[CUSTOM]** — [open_clip LICENSE](https://github.com/mlfoundations/open_clip/blob/main/LICENSE); [HF siglip2-base](https://huggingface.co/google/siglip2-base-patch16-224); [HF MobileCLIP2-S0](https://huggingface.co/apple/MobileCLIP2-S0)

**Closed-vocabulary detectors**
- The MediaPipe, torchvision, RF-DETR, D-FINE and YOLOX pretrained weights discussed above are trained on COCO's 80 object labels — [MediaPipe object detector](https://developers.google.com/edge/mediapipe/solutions/vision/object_detector)
- On COCO's own classes, closed-set detectors trained on COCO score 68.8 (DINO-R50) and 75.6 (DINO-Swin-L) F1 at IoU 0.5, against 69.8 for the open-set Grounding DINO-T, so an open-vocabulary detector gives up little on the classes a COCO detector knows — [Rex-Omni paper](https://arxiv.org/abs/2510.12798)

**Vision LLM model licences relevant to the "just use the VLM" option**
- Qwen2.5-VL-7B, Qwen3-VL-2B/4B/8B and SmolVLM2-2.2B are tagged Apache-2.0; Qwen2.5-VL-3B is under the `qwen-research` licence **[NC]**; Gemma 3 and PaliGemma 2 are under the Gemma terms and gated **[CUSTOM] [GATED]** — [HF Qwen3-VL-4B](https://huggingface.co/Qwen/Qwen3-VL-4B-Instruct); [HF Qwen2.5-VL-3B](https://huggingface.co/Qwen/Qwen2.5-VL-3B-Instruct); [HF gemma-3-4b-it](https://huggingface.co/google/gemma-3-4b-it)

### Inferences
- A COCO-class detector alone is the wrong tool for "index every item": it will draw boxes for bottles, cups, bowls, books, laptops and phones and silently treat most groceries, clothes, cables and documents as background. It remains useful only as a fast, cheap source of boxes and counts for the classes it knows.
- "Just ask the vision LLM" is the right first version for sparse scenes (a drawer with ten things) and is weakest exactly where the feature is most valuable: packed shelves with many small or repeated items, where 3B to 7B open models scored near zero F1 on Dense200. Expect misses and duplicates there, and design the UI around confirm-and-correct.
- The evidence that small VLMs beat Grounding DINO-T on LVIS at loose IoU means the VLM is the stronger namer and the detector the stronger finder. That supports a hybrid: let an open-vocabulary detector (or its objectness proposals) find and count regions, and let the VLM name and describe them, either from the whole photo with boxes as hints or from crops reusing the planned single-item tagging path.
- Per-crop classification scales linearly with item count: 30 crops through CLIP is cheap (tens of milliseconds each on CPU would be typical, unmeasured here), but 30 crops through a multi-second VLM is minutes on a CPU, so crop-level VLM tagging should be lazy or on demand.
- Even the best published open-vocabulary system is well below human agreement (55.7 vs 74.0 cgF1 on SA-Co/Gold, with the permissive OWLv2 at 24.5), so no option removes the need for a human confirmation step.

### Gaps
- No benchmark or peer-reviewed comparison on household clutter, cupboards, pantry shelves or drawers photographed with phones was found. All evidence above is transfer from COCO, LVIS, RF100-VL, SA-Co and dense-object benchmarks.
- No head-to-head of "open-vocabulary detector" vs "class-agnostic proposals + CLIP" vs "VLM" on one dataset with the small models that run locally (OWLv2-base, LLMDet-tiny, Florence-2-base, 2B to 8B VLMs) was found.
- The newest small local VLMs (for example Qwen3-VL 4B/8B) were not found in any dense-detection table; the Dense200 numbers are for Qwen2.5-VL, so the gap may have narrowed.
- The Rex-Omni page was truncated before its inference-speed section, and the Qwen3-VL figure comes from a search summary, not the PDF.

## 6. Runtimes for CPU and Raspberry Pi 5: ONNX Runtime, OpenVINO, NCNN, LiteRT, and the Raspberry Pi AI HAT (Hailo)

### Takeaway
All four runtimes install from small wheels (5 to 60 MB, versus about 0.5 GB for PyTorch) on both x86_64 and aarch64, so a torch-free deployment is realistic for any detector that exports cleanly. On a Raspberry Pi 5, runtime choice is worth 2x to 4.5x (NCNN 67 ms vs ONNX Runtime 126 ms vs PyTorch 299 ms for a nano CNN), and transformer detectors are an order of magnitude slower than nano CNNs (RT-DETR-L 1.8 s FP32). The Hailo AI HAT+ gives 100+ FPS for CNN detectors but compiling your own model needs Hailo's tooling and account.

### Cited Findings

**Packages (PyPI, 30 Nov 2026)**

| Runtime | Version (upload date) | Licence | Linux x86_64 wheel | Linux aarch64 wheel | Notes | Source |
|---|---|---|---|---|---|---|
| ONNX Runtime | 1.32.0 (2026-11-13) | MIT | 27.8 MB | 23.2 MB | requires Python >= 3.11; deps `numpy`, `protobuf`, `flatbuffers`, `packaging` | [PyPI onnxruntime](https://pypi.org/project/onnxruntime/) |
| OpenVINO | 2026.4.1 (2026-10-01) | Apache-2.0 | 59.1 MB | 30.3 MB (manylinux_2_35) | deps `numpy`, `openvino-telemetry` | [PyPI openvino](https://pypi.org/project/openvino/) |
| ncnn | 1.0.20261020 (2026-10-20) | BSD-3 | 11.0 MB | 4.9 MB | converter `pnnx` (29 MB) depends on `torch` | [PyPI ncnn](https://pypi.org/project/ncnn/); [PyPI pnnx](https://pypi.org/project/pnnx/) |
| LiteRT | `ai-edge-litert` 2.4.1 (2026-11-26) | Apache-2.0 (repo) | 21.1 MB | 16.6 MB | old `tflite-runtime` last released 2.14.0 on 2023-10-03 | [PyPI ai-edge-litert](https://pypi.org/project/ai-edge-litert/); [LiteRT LICENSE](https://github.com/google-ai-edge/LiteRT/blob/main/LICENSE); [PyPI tflite-runtime](https://pypi.org/project/tflite-runtime/) |
| PyTorch (for contrast) | 2.15.0 (2026-10-28) | BSD-style mix | 539.1 MB | 483.6 MB | requires Python >= 3.11 | [PyPI torch](https://pypi.org/project/torch/) |
| ExecuTorch | 1.6.0 (2026-11-04) | BSD-3-Clause | 25.3 MB | 23.3 MB | Python package pins `torch==2.15.0` | [PyPI executorch](https://pypi.org/project/executorch/) |

**Raspberry Pi 5 measurements**
- Ultralytics' Pi 5 benchmark (640 px, FP32, inference only, Ultralytics 8.4.108), YOLO26n: PyTorch 299.09 ms, TorchScript 353.20, ExecuTorch 144.83, ONNX 125.99, LiteRT 123.30, OpenVINO 104.55, MNN 91.87, NCNN 67.03 ms per image; YOLO26s: PyTorch 848.65, ONNX 355.69, LiteRT 360.00, OpenVINO 281.78, MNN 237.24, NCNN 172.88 ms — [Ultralytics Raspberry Pi guide](https://docs.ultralytics.com/guides/raspberry-pi/)
- The guide states "NCNN delivers the best inference performance on Raspberry Pi devices"; its mAP column (0.476 for YOLO26n) is on a different scale from COCO val (40.9) and is not comparable — [Ultralytics Raspberry Pi guide](https://docs.ultralytics.com/guides/raspberry-pi/)
- Ultralytics blog (18 Nov 2026): Arm's open-source runtime ran YOLO26n at 36.60 ms on the Pi 5 CPU versus 67.20 ms for NCNN in the same test; a Hailo-8 on the AI HAT+ ran a quantized YOLO26n at 21.7 ms; the article says an accelerator "pays off" for several streams or larger models — [Ultralytics blog: Raspberry Pi object detection](https://www.ultralytics.com/blog/raspberry-pi-object-detection)
- Arm, RT-DETR-L on a Pi 5 with ONNX Runtime 1.27.0 (CPU EP with KleidiAI, 5000 runs): FP32 p50 1782.475 ms (0.56 FPS, 125.8 MB model, 540 MB peak memory); mixed INT8 673.121 ms (1.48 FPS, 38.4 MB, 390 MB peak), mAP 50.75 — [Arm/rtdetr-l-onnx-raspberry](https://huggingface.co/Arm/rtdetr-l-onnx-raspberry)
- Roboflow: "Expect about 1 frame per second on a Pi 4 and 4 on a Pi 5 with a nano-sized detection model" — [Deploy RF-DETR to Raspberry Pi](https://roboflow.com/how-to-deploy/deploy-rf-detr-to-raspberry-pi)

**Laptop and desktop CPU measurements**
- YOLOv8 (640 px, variant not stated): Core i7-6700 PyTorch 78.8 ms, ONNX Runtime 53.7 ms, OpenVINO 41.2 ms; Core i9-9820X 28.7 / 24.1 / 10.9 ms; the paper concludes "OpenVINO achieves the lowest inference time on CPUs" — [arXiv 2607.11356](https://arxiv.org/abs/2607.11356)
- RF-DETR Small on a 4-core x86 host: OpenVINO fp32 373.65 ms, TorchScript 377.9 ms, eager PyTorch 401.6 ms, ONNX Runtime fp32 546.9 ms — [RF-DETR OpenVINO export docs](https://rfdetr.roboflow.com/latest/exports/openvino/)
- YOLO26 CPU ONNX reference speeds: n 38.9 ms, s 87.2 ms, m 220.0 ms, l 286.2 ms, x 525.8 ms — [YOLO26 docs](https://docs.ultralytics.com/models/yolo26/)
- MediaPipe on a Pixel 6 CPU: EfficientDet-Lite0 int8 29.31 ms, float32 61.30 ms; EfficientDet-Lite2 int8 70.91 ms, float32 197.98 ms — [MediaPipe object detector](https://developers.google.com/edge/mediapipe/solutions/vision/object_detector)

**Quantization behaviour for transformer detectors**
- RF-DETR INT8 via OpenVINO/NNCF: 3.6x smaller, 0.4 mAP drop, but slower than fp32 on the test host; INT8 via ONNX static QDQ: about 1.4x faster, about 3x smaller, 2.65 to 2.67 mAP drop; OpenVINO fp16 saves storage, not compute — [RF-DETR OpenVINO export docs](https://rfdetr.roboflow.com/latest/exports/openvino/); [RF-DETR ONNX export docs](https://rfdetr.roboflow.com/latest/exports/onnx/)
- RF-DETR docs note that computing in f16 precision under OpenVINO collapsed to zero detections on an Apple M4 Max with RF-DETR Nano, so `RFDETRInference` forces f32 compute — [RF-DETR OpenVINO export docs](https://rfdetr.roboflow.com/latest/exports/openvino/)

**Raspberry Pi AI HAT+ (Hailo)**
- Variants: AI HAT+ 13 TOPS (Hailo-8L), AI HAT+ 26 TOPS (Hailo-8), and AI HAT+ 2 with a Hailo-10H (40 TOPS, 8 GB onboard memory, "supports LLMs and VLMs up to about 6 billion parameters"); Raspberry Pi 5 only, via PCIe; `rpicam-apps` and Picamera2 can use the NPU **[PAID hardware]** — [Raspberry Pi AI HAT+ documentation](https://www.raspberrypi.com/documentation/accessories/ai-hat-plus.html)
- Hailo Model Zoo is MIT-licensed; Hailo-8/8L are served by the v2.x branch with Dataflow Compiler v3.x, while `master` targets Hailo-10 and Hailo-15 — [hailo_model_zoo README](https://github.com/hailo-ai/hailo_model_zoo)
- Precompiled COCO detectors on Hailo-8L, float mAP and FPS at batch 1: `yolox_tiny` 31.29 / 214 (416 px); `yolox_s_leaky` 37.31 / 109; `nanodet_repvgg` 28.69 / 186; `damoyolo_tinynasL20_T` 40.72 / 94; `efficientdet_lite0` 26.56 / 76; `ssd_mobilenet_v2` 23.06 / 131; `detr_resnet_v1_18_bn` 31.57 / 19 (800 px); and from copyleft sources `yolov8n` 36.42 / 202, `yolov8s` 44.01 / 110, `yolov11n` 37.6 / 129 **[AGPL]**, `yolov6n` 32.4 / 356 **[GPL]** — [Hailo-8L object detection zoo](https://github.com/hailo-ai/hailo_model_zoo/blob/v2.17/docs/public_models/HAILO8L/HAILO8L_object_detection.rst)
- Compiling a custom model requires the Hailo Dataflow Compiler: "In case you are not Hailo customer please contact hailo.ai"; DFC documentation sits in the Hailo Developer Zone; the Pi examples (MIT) target Hailo-8 and Hailo-8L and use YOLOv6 Nano in the simple detection demo **[ACCOUNT]** — [hailo_model_zoo README](https://github.com/hailo-ai/hailo_model_zoo); [hailo-rpi5-examples README](https://github.com/hailo-ai/hailo-rpi5-examples)

### Inferences
- Deploying without a full PyTorch install: do the export once at build time (PyTorch needed only on the developer machine or in CI), commit or download the resulting `.onnx` / OpenVINO IR / `.tflite` / ncnn files, and depend only on `onnxruntime` (cross-platform default, MIT, 23 to 28 MB) at run time. That also removes `transformers`, `torchvision` and the CUDA wheels from the user's install.
- Suggested runtime per target: ONNX Runtime as the single default on both laptop and Pi (one artifact, one code path); OpenVINO as an optional accelerator on Intel/AMD laptops (1.3x to 2.2x faster than ONNX Runtime in the measurements above, but note the `openvino-telemetry` dependency, whose behaviour at inference time was not checked); NCNN only for CNN detectors such as YOLOX on the Pi (fastest there, but ViT/DETR operators are a conversion risk).
- Order-of-magnitude expectations on a Pi 5 CPU for one photo: nano CNN (YOLOX-Tiny class) about 0.1 s; RF-DETR Nano about 0.25 s by Roboflow's rough figure; RT-DETR-L 0.7 to 1.8 s (Arm's measurement); Grounding DINO-class open-vocabulary detectors tens of seconds. For a one-shot snapshot (not video) every permissive closed-vocabulary detector is fast enough on a Pi 5 without a HAT.
- The AI HAT+ (Hailo-8/8L) therefore does not solve this feature's real bottleneck, which is open-vocabulary naming. It accelerates closed-vocabulary CNNs that are already fast enough and adds a proprietary compile step. The AI HAT+ 2 (Hailo-10H) is the only variant aimed at VLMs and is the one worth a look if the vision-LLM path is too slow on a bare Pi.
- A modest laptop GPU (GTX 1650 class) gives about 10x on transformer detectors (Grounding DINO 0.55 s vs 2.4 to 7.6 s) and makes real-time closed-vocabulary detection trivial; expose it as an optional ONNX Runtime CUDA provider, not a requirement.

### Gaps
- No measured Pi 5 numbers for YOLOX, D-FINE, RF-DETR, OWLv2, Florence-2 or SAM 2 under any runtime; the estimates above are extrapolations and should be benchmarked.
- Whether NCNN or LiteRT can convert DETR-family detectors (deformable attention, grid sample) reliably was not verified; RF-DETR documents LiteRT and TFLite exports, but no latency.
- Behaviour of `openvino-telemetry` (what it sends, and when) was not checked (UNVERIFIED); it matters for the "no network calls" requirement.
- Prices of the AI HAT+ variants and whether any open-vocabulary detector or RF-DETR/D-FINE is available as a precompiled Hailo model were not verified.
- How `hailort` Python bindings are installed (they are not on PyPI) was not checked.

## 7. Datasets and pretrained models for shelves, groceries and clothes, and their licences

### Takeaway
The obvious domain datasets are not permissive: SKU-110K is academic and non-commercial only, DeepFashion2 is gated behind a request form, and Objects365 describes itself as available "for the academic purpose only". Fashionpedia and COCO license their annotations under CC BY 4.0 but not the images. Community models fine-tuned on these sets carry permissive tags that do not settle the dataset terms.

### Cited Findings
- SKU-110K (dense retail shelves): "The dataset is provided for the exclusive use by the recipient and solely for academic and non-commercial purposes." **[NC]** — [SKU110K_CVPR19 README](https://github.com/eg4000/SKU110K_CVPR19)
- Objects365: annotations are "licensed under a Creative Commons Attribution 4.0 License"; the dataset is "available for the academic purpose only"; "The Objects365 Consortium does not own the copyright of the images" and image use must follow the Flickr Terms of Use **[NC]** — [Objects365 download page](https://www.objects365.org/download.html)
- D-FINE's authors warn that Objects365-trained checkpoints "may be subject to the Objects365 dataset terms and should not be assumed to be commercially cleared under the D-FINE license" — [D-FINE README](https://github.com/Peterande/D-FINE)
- COCO: annotations belong to the COCO Consortium and are under CC BY 4.0; "The COCO Consortium does not own the copyright of the images. Use of the images must abide by the Flickr Terms of Use." (quoted from a dataset card reproducing the official terms; the official page is script-rendered and could not be read) — [MSCOCO dataset card](https://huggingface.co/datasets/shunk031/MSCOCO)
- Fashionpedia: annotations, ontology and website "are licensed under a Creative Commons Attribution 4.0 License"; "The Fashionpedia does not own the copyright of the images", whose use must follow the terms of the image hosts (Flickr, Unsplash, Burst, Freestocks, Kaboompics, Pexels) — [Fashionpedia terms of use](https://fashionpedia.github.io/home/data_license.html)
- Fashionpedia's download page says it can "present all 13 garment classes in DeepFashion2 with 11 main garment categories" (plus one garment part and seven attributes) — [Fashionpedia download page](https://fashionpedia.github.io/home/Fashionpedia_download.html)
- DeepFashion2: 801K clothing items with boxes, landmarks and masks; "You need fill in the form to get password for unzipping files"; the README contains no licence text **[ACCOUNT]** — [DeepFashion2 README](https://github.com/switchablenorms/DeepFashion2)
- The original DeepFashion release agreement from the same lab restricts the data to non-commercial research purposes and bars redistribution (a search-result summary; it is not the DeepFashion2 form) **[NC]** — [DeepFashion project page](https://mmlab.ie.cuhk.edu.hk/projects/DeepFashion.html)
- LVIS is the long-tail benchmark used for the zero-shot numbers in section 4; LLMDet notes "LVIS shares the same images with COCO" — [LLMDet README](https://github.com/iSEE-Laboratory/LLMDet)
- torchvision's general rule: pre-trained weights "may have their own licenses or terms and conditions derived from the dataset used for training" — [torchvision models](https://docs.pytorch.org/vision/stable/models.html)
- Detectron2's zoo shows weights can carry a different licence from code (CC BY-SA 3.0 vs Apache-2.0) **[SHARE-ALIKE]** — [Detectron2 MODEL_ZOO.md](https://github.com/facebookresearch/detectron2/blob/main/MODEL_ZOO.md)
- Community checkpoints for shelves: `is36e/detr-resnet-50-sku110k` (167 MB, tagged Apache-2.0), `benjamintli/dfine-xl_sku110k` (tagged Apache-2.0), `chistopat/sku110k-yolo11-object-detector` (tagged `other`, Ultralytics-based) — [HF sku110k search](https://huggingface.co/models?search=sku110k); [is36e/detr-resnet-50-sku110k](https://huggingface.co/is36e/detr-resnet-50-sku110k)
- Community checkpoints for clothes: `yainage90/fashion-object-detection` (174 MB, tagged MIT) and `valentinafeve/yolos-fashionpedia` (123 MB, tagged MIT) — [yainage90/fashion-object-detection](https://huggingface.co/yainage90/fashion-object-detection); [valentinafeve/yolos-fashionpedia](https://huggingface.co/valentinafeve/yolos-fashionpedia)
- Dataset reach into popular weights: RF-DETR and LW-DETR are pretrained on Objects365; MM Grounding DINO's released variants are trained on combinations of Objects365, GoldG, GRIT and V3Det; Grounding DINO-T on O365, GoldG and Cap4M — [RF-DETR paper](https://arxiv.org/abs/2511.09554); [LW-DETR README](https://github.com/Atten4Vis/LW-DETR); [MM-GDINO README](https://github.com/open-mmlab/mmdetection/tree/main/configs/mm_grounding_dino)

### Inferences
- A model card's `apache-2.0` or `mit` tag on a checkpoint fine-tuned on SKU-110K does not override the dataset's "solely for academic and non-commercial purposes" condition. A free, non-commercial MIT app might be within the spirit of that condition, but MIT explicitly lets downstream users go commercial, so bundling such weights is a mismatch. Safer: do not ship SKU-110K- or DeepFashion2-derived weights; let users opt in to downloading them if at all.
- Whether a dataset licence legally binds weights trained on it is unsettled; the conservative reading (shared by torchvision's documentation and the D-FINE authors) is that it might. By that reading, nearly every strong detector's weights (anything touching Objects365) carries some residual ambiguity, and the practical mitigation is to prefer weights whose publisher makes an explicit licence grant (Roboflow for RF-DETR, Google for OWLv2) or that are trained on COCO only (D-FINE `*_coco`, YOLOX).
- For clothes, Fashionpedia is the most usable source (CC BY 4.0 annotations, and its taxonomy covers DeepFashion2's garment classes), and garment categories are also the kind of thing an open-vocabulary detector or VLM handles from text prompts without any fine-tuning.
- Domain fine-tuning is probably unnecessary for a first version: an SKU-110K-style model only finds unnamed "product" boxes on retail shelves, which objectness proposals from OWLv2 can approximate without the licence problem.

### Gaps
- The LVIS annotation licence could not be read from the official site (script-rendered; UNVERIFIED).
- The exact DeepFashion2 terms (the request form) were not retrieved (UNVERIFIED); only the original DeepFashion agreement was found.
- The official COCO terms page could not be fetched directly; the quote above is from a third-party reproduction.
- Licences of V3Det, GoldG (GQA, Flickr30k Entities), GRIT, Open Images and other grocery datasets (RPC, Freiburg Groceries, MVTec D2S, Grocery Store Dataset) were not checked.
- Training data and exact provenance of the two fashion detectors on Hugging Face were not verified beyond their licence tags.

## 8. Ranked recommendation: best default, a lighter fallback for Raspberry Pi 5, and what to avoid

### Takeaway
Answer to "detector, open-vocabulary detector, or just a vision LLM?": use the vision LLM as the namer and a permissive open-vocabulary detector as the finder and counter, with a closed-vocabulary COCO detector only as an optional speed aid; fall back to vision-LLM-only on hardware that cannot run the open-vocabulary detector. Avoid Ultralytics entirely.

### Cited Findings
- Open-vocabulary detectors out-localise general VLMs zero-shot (15.7 vs 5.6 to 11.6 mAP on RF100-VL; 36.9 vs about 1 F1 on Dense200 for 3B to 7B open VLMs), while those VLMs out-recognise Grounding DINO-T on long-tail LVIS at loose IoU (55.8 to 57.7 vs 47.7 F1) — [Roboflow100-VL paper](https://arxiv.org/abs/2505.20612); [Rex-Omni paper](https://arxiv.org/abs/2510.12798)
- Permissive for code and weights: OWLv2 (Apache-2.0, explicit for checkpoints), LLMDet and MM Grounding DINO (Apache-2.0), Florence-2 (MIT), SAM 2 (Apache-2.0), RF-DETR N/S/M/L and Seg (Apache-2.0), D-FINE (Apache-2.0), YOLOX (Apache-2.0) — [OWL-ViT/OWLv2 README](https://github.com/google-research/scenic/tree/main/scenic/projects/owl_vit); [LLMDet README](https://github.com/iSEE-Laboratory/LLMDet); [HF Florence-2-base](https://huggingface.co/microsoft/Florence-2-base); [RF-DETR README](https://github.com/roboflow/rf-detr); [D-FINE](https://github.com/Peterande/D-FINE); [YOLOX LICENSE](https://github.com/Megvii-BaseDetection/YOLOX/blob/main/LICENSE)
- Not shippable in an MIT app: Ultralytics code and weights (AGPL-3.0, "All Ultralytics YOLO trained models fall under the AGPL-3.0 License by default"); YOLO-World (GPL-3.0); YOLOE (AGPL-3.0); DEIMv2 ("Commercial Use ... is not permitted"); YOLO-NAS weights ("you may not use the Software for any commercial use"); RF-DETR Atto/Femto/Pico/XL/2XL (PML-1.0, platform plan required); SAM 3 (custom licence, gated) — [Ultralytics licensing](https://www.ultralytics.com/license); [YOLO-World README](https://github.com/AILab-CVC/YOLO-World); [YOLOE LICENSE](https://github.com/THU-MIG/yoloe/blob/main/LICENSE); [DEIMv2 LICENSE.md](https://github.com/Intellindust-AI-Lab/DEIMv2/blob/main/LICENSE.md); [LICENSE.YOLONAS.md](https://github.com/Deci-AI/super-gradients/blob/master/LICENSE.YOLONAS.md); [rf-detr_plus LICENSE](https://github.com/roboflow/rf-detr_plus/blob/main/LICENSE); [SAM 3 LICENSE](https://github.com/facebookresearch/sam3/blob/main/LICENSE)
- CPU cost anchors: Grounding DINO 1.5 to 7.6 s per image on Intel desktop CPUs and 13.6 s or more on an Arm edge CPU; RF-DETR Small 0.37 to 0.55 s on four x86 cores; nano CNN 67 to 126 ms and RT-DETR-L 0.67 to 1.78 s on a Raspberry Pi 5 — [arXiv 2607.11356](https://arxiv.org/abs/2607.11356); [RF-DETR OpenVINO export docs](https://rfdetr.roboflow.com/latest/exports/openvino/); [Ultralytics Raspberry Pi guide](https://docs.ultralytics.com/guides/raspberry-pi/); [Arm/rtdetr-l-onnx-raspberry](https://huggingface.co/Arm/rtdetr-l-onnx-raspberry)
- Network and account touchpoints to design around: `rfdetr` and Hugging Face checkpoints download on first use; Roboflow's Inference path needs `ROBOFLOW_API_KEY`; SAM 3, DINOv3 and Gemma-family weights are gated; Hailo compilation needs Hailo's tooling — [rfdetr model_weights.py](https://github.com/roboflow/rf-detr/blob/develop/src/rfdetr/assets/model_weights.py); [Deploy RF-DETR to Raspberry Pi](https://roboflow.com/how-to-deploy/deploy-rf-detr-to-raspberry-pi); [HF sam3](https://huggingface.co/facebook/sam3); [hailo_model_zoo README](https://github.com/hailo-ai/hailo_model_zoo)

### Inferences

**Rank 1, best default (laptop or desktop, CPU-only; faster with any GPU): hybrid "find with an open-vocabulary detector, name with the vision LLM", run as a background job.**
1. Finder, first choice: **OWLv2 base** (`google/owlv2-base-patch16-ensemble`; Apache-2.0 code and weights; 620 MB fp32, about 160 MB as int8 ONNX). Reasons: the only option whose authors explicitly license the checkpoints as Apache-2.0; label embeddings for a household vocabulary can be precomputed and cached so one image pass covers any number of labels; objectness scores give prompt-free "there is a thing here" boxes for items the vocabulary misses. Cost: 960x960 ViT-B, several seconds per photo on a CPU (unmeasured; benchmark first).
2. Finder, second choice: **LLMDet-tiny or MM Grounding DINO-tiny** (Apache-2.0, 692 MB), when the label list is short, for example the nouns the vision LLM just listed for this photo. Higher reported zero-shot LVIS accuracy; 1.5 to 7.6 s per pass on desktop CPUs at 1200x800; 256-token prompt limit.
3. Finder, third choice: **Florence-2-base** (MIT, 463 MB) in `<OD>` or `<DENSE_REGION_CAPTION>` mode, if one small model that needs no vocabulary is preferred; lowest accuracy of the three.
4. Namer: the already-planned Ollama vision LLM, given the whole photo plus the detector's boxes or crops, with a confirm-and-correct screen. Run crop-level tagging lazily.
5. Optional speed aid: **RF-DETR Nano or Small** (Apache-2.0, 48.4 / 53.0 COCO AP) or **D-FINE-N/S** (Apache-2.0, COCO-only weights, 15 / 41 MB) for instant boxes on the COCO classes and for counting repeated items. Use RF-DETR-Seg (Apache-2.0) only if masks are needed for nicer crops.
6. Packaging: export to ONNX at build time and depend on `onnxruntime` (MIT) only; pre-seed model files so the first run works offline; offer OpenVINO and a CUDA provider as optional accelerators.

**Rank 2, lighter fallback for Raspberry Pi 5 (8 or 16 GB): vision-LLM-only listing as a queued job, plus a tiny permissive closed-vocabulary detector for immediate boxes and counts.**
1. Detector: **D-FINE-N** (Apache-2.0, 4 M parameters, 42.8 AP, 15 MB, COCO-only training data) or **RF-DETR Nano** (Apache-2.0, 48.4 AP, 29 MB as int8 ONNX) through ONNX Runtime; if a transformer detector proves too slow or fails to convert, **YOLOX-Tiny or YOLOX-S** (Apache-2.0, 32.8 / 40.5 AP) through NCNN or ONNX Runtime.
2. Keep the open-vocabulary finder as an opt-in "thorough scan" on the Pi (tens of seconds expected), or offload it to a laptop on the same Wi-Fi when one is available.
3. Do not make the AI HAT+ (Hailo-8/8L) a requirement: the closed-vocabulary detectors above are already fast enough for single photos, and custom models need Hailo's compiler. The AI HAT+ 2 (Hailo-10H) is the variant to evaluate if the vision LLM itself is the bottleneck.

**Rank 3, minimum viable version (if only one thing is built first): vision LLM only**, with the prompt asking for an itemised list, accepting weak recall on densely packed shelves, and adding the open-vocabulary finder in the next iteration.

**What to avoid, and why**
- **Ultralytics (`ultralytics`: YOLOv5/v8/11/12/26, its RT-DETR, YOLO-World, YOLOE, FastSAM)**: AGPL-3.0 on code and, by Ultralytics' statement, on weights and derived models; would force the whole app to AGPL-3.0 or a paid Enterprise licence.
- **Other copyleft YOLO lines**: YOLOv9 and YOLOv7 original repos and YOLOv6 (GPL-3.0), YOLOv10 and YOLOv12 (AGPL-3.0), YOLO-World and MMYOLO (GPL-3.0).
- **DEIMv2**: custom non-commercial licence (dated 2026) despite Apache-tagged third-party conversions; also depends on DINOv3 (custom licence, gated). Use DEIM v1 or D-FINE instead.
- **RF-DETR Atto, Femto, Pico, XL, 2XL (`rfdetr[plus]`)**: PML-1.0 needs a Roboflow platform plan and permits usage tracking; never install the `plus` extra. Also avoid the Roboflow Inference server path, which needs an API key.
- **YOLO-NAS**: weights are non-commercial and non-redistributable; the package has been unmaintained since April 2024 and pins `numpy<=1.23`.
- **SAM 3 / SAM 3.1**: custom SAM License, gated download, 3.4 GB, CUDA GPU required. Use SAM 2.1 tiny or small (Apache-2.0) if a segment-everything stage is wanted.
- **Detectron2 model zoo**: CC BY-SA 3.0 weights (share-alike) and a source-only install; no advantage over the options above.
- **Rex-Omni, Grounding DINO 1.5 / DINO-X, MobileCLIP weights, Qwen2.5-VL-3B, Gemma-family VLMs**: custom, research-only, gated or API-only terms.
- **Bundling weights fine-tuned on SKU-110K or DeepFashion2**: academic or non-commercial dataset terms that an MIT licence cannot pass on.
- **PyTorch as a runtime dependency on the Pi**: 2.4x to 4.9x slower than ONNX Runtime or NCNN for the same model and about 0.5 GB to install.

### Gaps
- The ranking between OWLv2, LLMDet-tiny and Florence-2 for household shelves is reasoned from architecture, licences and transfer benchmarks, not from a test on cupboard photos. A 30 to 50 photo in-house set (sparse drawer, packed pantry shelf, wardrobe, cable box) with hand-counted items would settle it in a day and should gate the decision.
- CPU and Raspberry Pi 5 latency for the three recommended finders is unmeasured; if OWLv2-base exceeds the acceptable wait on target laptops, the fallback order changes.
- The vision-LLM side (which Ollama model, its CPU latency, and its own detection or pointing ability) was outside this scope and interacts strongly with the recommendation.
- Legal questions left open: whether dataset terms (Objects365 "academic purpose only") bind Apache-licensed weights, and whether a separate-process AGPL plug-in would be defensible. Both are avoided, not resolved, by the recommendations above.
