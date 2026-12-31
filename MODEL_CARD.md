# FileTract restoration U-Net

## Day 3 smoke checkpoints

The 481,745-parameter grayscale residual U-Net uses three encoder and decoder
stages, skip connections, and channel widths of 16/32/64/128. It predicts
a correction to the degraded image. Inputs are NCHW float tensors in
`[0, 1]` with one grayscale channel. Height and width must be multiples
of eight. Clamp predictions to `[0, 1]` when exporting images.

Both smoke runs used the same two 128 × 128 training patches, seed 1729,
120 FP32 updates, AdamW at learning rate 0.001, and L1 loss. Each checkpoint
was reloaded on CPU, and the reloaded model reproduced the saved run's predictions
within floating-point tolerance.

| Device | Initial L1 | Final L1 | Median step | Patches/s |
| --- | ---: | ---: | ---: | ---: |
| Xeon W-2133, 4 PyTorch threads | 0.06254 | 0.03182 | 57.6 ms | 34.7 |
| Quadro P1000, CUDA 11.8 | 0.06254 | 0.03248 | 32.2 ms | 62.1 |

Median step time excludes the first five updates and includes forward,
backward, and optimizer work on a resident batch. CUDA peak PyTorch memory
was 33.9 MiB allocated and 40 MiB reserved. These figures describe the
smoke run and exclude driver and non-PyTorch memory. Data loading, validation,
and checkpoint I/O are outside the step timing.

The smoke checkpoints were deliberately overfit to two patches to verify
trainability and reload behavior. Day 8 measures OCR impact using the selected
checkpoint from the full Day 4 training run.

## Reproduce

```powershell
.venv\Scripts\python.exe -m scripts.day3_train --device cuda
.venv\Scripts\python.exe -m scripts.day3_train --device cpu
```

The commands write `smoke-cuda.pt`, `smoke-cpu.pt`, and JSON reports with
loss traces, timings, and checkpoint checksums in `artifacts/day3/`.
Use `ml.restoration.load_checkpoint` to load these weights on CPU.

## Day 4 full training run

The CUDA run uses 2,000 aligned patch pairs, batch size 2, 10 epochs,
seed 1729, FP32, and AdamW with L1 loss and a learning rate of 0.001.
The dataset retains the Day 2 validation and test cohorts.
The trainer preloads uint8 patches on the host and normalizes each batch on the
training device. It shuffles patches each epoch with a seeded generator.

The trainer writes `run.json`, `epochs.jsonl`, and one CPU-loadable model
checkpoint per epoch under `artifacts/day4/training/`. The log includes the
mean training L1, timing, and checkpoint SHA-256. These checkpoints save
model weights and run metadata for inference and selection.

- The Quadro P1000 completed all 10 epochs and 10,000 updates. Mean training L1
  fell from 0.04992 in epoch 1 to 0.01662 in epoch 10.
- Total epoch time was 157.0 seconds, including batch handling and GPU
  transfers. Patch preload took another 30.9 seconds. Startup and checkpoint
  writes are outside those figures. Peak PyTorch CUDA memory was 33.9 MiB
  allocated and 40.0 MiB reserved.
- All ten checkpoint hashes matched the epoch log, and each checkpoint
  produced a finite 128 × 128 prediction after reloading on CPU.

Day 5 used validation OCR metrics to choose a checkpoint. Training L1
measures fit to the training patches.
See the [README](README.md#day-4-training-and-full-page-restoration) for
reproduction commands.

## Day 5 selected checkpoint

Epoch 10 had the lowest aggregate CER (18.80%) and WER (36.79%) across all
ten candidates on the 30 validation invoices. The selected copy is
`artifacts/day5/selected.pt`, SHA-256
`9b755243541a6c6a4393d6d199217e24604f190c1a47b96a357a122d3cdf5fc3`.
Its hash matches `epoch-010.pt`, and both copies produced identical
predictions on the CPU verification input. Day 6 can load it with
`ml.restoration.load_checkpoint` and the same 128-pixel tiles, 32-pixel
overlap, and batch size of four used in validation.

Always restoring increased character errors on six validation invoices
compared with direct OCR. Preserve source images and retain the direct OCR
candidate when integrating confidence-based routing. See the
[benchmark report](BENCHMARKS.md#day-5-checkpoint-validation) for examples.

Day 6 uses these weights in always-restore mode and on pages routed to
restoration by adaptive mode. The [frozen configuration](configs/day6.json)
records the checkpoint fingerprint and inference settings. On the
validation cohort, the adaptive policy ran restoration on eight pages
and kept both OCR candidates on each of them.

On the Day 8 held-out invoices, always restoring reached 13.66% CER and
24.47% WER. Adaptive reached 29.50% CER and 40.27% WER while restoring
9 of 30 pages. Always restoring increased character edits on five pages
relative to direct OCR. [Held-out benchmark and examples](BENCHMARKS.md#day-8-held-out-benchmark)

Day 9 verified the same checkpoint in a fresh Windows environment with the
CPU-only PyTorch build. The API demo and all held-out OCR outputs matched
the expected routing and accuracy results. The selected weights are a local
release asset required by the frozen configuration.

The v0.1.0 local bundle includes the exact selected checkpoint and English
OCR weights. Check both against `SHA256SUMS.txt` at the bundle root.
[Release notes](RELEASE_NOTES.md)

Day 7 preloads the same checkpoint once per FastAPI worker on startup.
The API uses the shared four-mode pipeline and reports the checkpoint
fingerprint when restoration runs.

## Full-page inference

The CPU runner uses 128 × 128 tiles with 32-pixel overlaps and a batch of
four tiles. It pads the right and bottom edges by replicating source pixels,
blends the predictions with normalized separable linear weights, then crops
back to the source dimensions and clamps to the 8-bit grayscale range.
The output preserves the source pixel coordinate system.

The Day 3 CUDA smoke checkpoint and the Day 4 epoch-10 checkpoint both
restored a 960 × 840 training invoice at its source dimensions on CPU.
The epoch-10 output is `artifacts/day4/restored-epoch-010.png` and had a
pixel range of 7–255. This run took 1.43 seconds on four CPU threads,
including image decoding and excluding checkpoint load and PNG writing.
Tests also check odd and tiny image sizes, exact grid dimensions, overlap
blending, and range clamping.
