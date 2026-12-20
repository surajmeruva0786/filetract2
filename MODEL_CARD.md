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

The checkpoints were deliberately overfit to two patches. They establish
trainability and reload behavior. Restoration quality on unseen invoices
and OCR impact remain to be evaluated.

## Reproduce

```powershell
.venv\Scripts\python.exe -m scripts.day3_train --device cuda
.venv\Scripts\python.exe -m scripts.day3_train --device cpu
```

The commands write `smoke-cuda.pt`, `smoke-cpu.pt`, and JSON reports with
loss traces, timings, and checkpoint checksums in `artifacts/day3/`.
Use `ml.restoration.load_checkpoint` to load these weights on CPU.

## Day 4 training plan

Use 2,000 training patch pairs, batch size 2, and the measured model widths.
Generate the larger set in a separate directory with seed 1729 and
`--patches-per-variant 25`. Preserve the validation and test pages.
Start with 10 epochs and save a checkpoint and loss log each epoch.
At the measured rates, 10,000 steps take about 5.4 minutes of CUDA compute
or 9.6 minutes of CPU compute. Budget 30 minutes for the initial CUDA run,
including data loading, checkpointing, and a first-epoch timing check.
Adjust the run length from that first measured epoch.
