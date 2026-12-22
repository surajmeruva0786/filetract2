"""Train the residual U-Net on paired patches and save every epoch."""

import argparse
from hashlib import sha256
import json
import math
from pathlib import Path
from time import perf_counter

import numpy as np
from PIL import Image
import torch
from torch.utils.data import DataLoader, TensorDataset

from ml.restoration import RestorationUNet


def read_patch(path: Path) -> np.ndarray:
    with Image.open(path) as image:
        if image.mode != "L" or image.size != (128, 128):
            raise ValueError(f"Expected a 128 × 128 grayscale patch: {path}")
        return np.array(image)


def load_dataset(root: Path) -> tuple[TensorDataset, str]:
    contents = (root / "train_patches.jsonl").read_bytes()
    rows = [json.loads(line) for line in contents.splitlines() if line.strip()]
    if not rows or any(row["split"] != "train" for row in rows):
        raise ValueError("Expected a nonempty, training-only patch manifest")
    if len({row["patch_id"] for row in rows}) != len(rows):
        raise ValueError("Duplicate patch IDs in training manifest")
    pairs = [
        torch.from_numpy(np.stack([read_patch(root / row[field]) for row in rows])).unsqueeze(1)
        for field in ("degraded_path", "clean_path")
    ]
    return TensorDataset(*pairs), sha256(contents).hexdigest()


def train(dataset: Path, output: Path, *, device: str, epochs: int, batch_size: int,
          learning_rate: float, seed: int, threads: int) -> None:
    if min(epochs, batch_size, threads) < 1 or not math.isfinite(learning_rate) or learning_rate <= 0:
        raise ValueError("Epochs, batch size, thread count, and learning rate must be positive")
    cuda = device == "cuda"
    if cuda and not torch.cuda.is_available():
        raise RuntimeError("CUDA was requested but is unavailable")
    if output.exists():
        raise FileExistsError(f"Choose a new training run directory: {output}")

    load_start = perf_counter()
    patches, manifest_sha256 = load_dataset(dataset)
    load_seconds = perf_counter() - load_start
    torch.set_num_threads(threads)
    torch.manual_seed(seed)
    loader = DataLoader(patches, batch_size=batch_size, shuffle=True, num_workers=0,
                        generator=torch.Generator().manual_seed(seed))
    if cuda:
        torch.cuda.reset_peak_memory_stats()
    model = RestorationUNet().to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=learning_rate)
    loss_fn = torch.nn.L1Loss()
    config = {
        "dataset": str(dataset),
        "manifest_sha256": manifest_sha256,
        "seed": seed,
        "device": device,
        "gpu": torch.cuda.get_device_name() if cuda else None,
        "torch": str(torch.__version__),
        "cpu_threads": threads,
        "patches": len(patches),
        "patch_size": 128,
        "widths": list(model.widths),
        "batch_size": batch_size,
        "epochs": epochs,
        "optimizer": "AdamW",
        "learning_rate": learning_rate,
        "loss": "L1",
        "precision": "float32",
        "load_seconds": load_seconds,
    }
    output.mkdir(parents=True)
    (output / "run.json").write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    print(f"Loaded {len(patches)} patch pairs in {load_seconds:.2f}s. Training on {device}.",
          flush=True)
    for epoch in range(1, epochs + 1):
        start = perf_counter()
        loss_total = torch.zeros((), device=device)
        for degraded, clean in loader:
            inputs = degraded.to(device, dtype=torch.float32).div_(255)
            targets = clean.to(device, dtype=torch.float32).div_(255)
            optimizer.zero_grad(set_to_none=True)
            loss = loss_fn(model(inputs), targets)
            loss.backward()
            optimizer.step()
            loss_total += loss.detach() * len(inputs)
        mean_loss = loss_total.item() / len(patches)
        epoch_seconds = perf_counter() - start
        if not math.isfinite(mean_loss):
            raise RuntimeError(f"Non-finite loss in epoch {epoch}")
        checkpoint = output / f"epoch-{epoch:03d}.pt"
        temporary = checkpoint.with_suffix(".tmp")
        torch.save({
            "schema_version": 1,
            "architecture": "residual-unet",
            "widths": list(model.widths),
            "patch_size": 128,
            "epoch": epoch,
            "model_state": {name: value.cpu() for name, value in model.state_dict().items()},
            "config": config,
            "mean_train_l1": mean_loss,
        }, temporary)
        temporary.replace(checkpoint)
        row = {
            "epoch": epoch,
            "steps": len(loader),
            "mean_train_l1": mean_loss,
            "epoch_seconds": epoch_seconds,
            "ms_per_step": 1000 * epoch_seconds / len(loader),
            "patches_per_second": len(patches) / epoch_seconds,
            "cuda_peak_allocated_mib": torch.cuda.max_memory_allocated() / 2**20 if cuda else None,
            "cuda_peak_reserved_mib": torch.cuda.max_memory_reserved() / 2**20 if cuda else None,
            "checkpoint": checkpoint.name,
            "checkpoint_sha256": sha256(checkpoint.read_bytes()).hexdigest(),
        }
        with (output / "epochs.jsonl").open("a", encoding="utf-8") as log:
            log.write(json.dumps(row) + "\n")
        print(f"Epoch {epoch}/{epochs}: L1 {mean_loss:.5f}, {epoch_seconds:.1f}s", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=Path("artifacts/day4-dataset"))
    parser.add_argument("--output", type=Path, default=Path("artifacts/day4/training"))
    parser.add_argument("--device", choices=("cpu", "cuda"), default="cuda")
    parser.add_argument("--epochs", type=int, default=10)
    parser.add_argument("--batch-size", type=int, default=2)
    parser.add_argument("--learning-rate", type=float, default=0.001)
    parser.add_argument("--seed", type=int, default=1729)
    parser.add_argument("--threads", type=int, default=4)
    args = parser.parse_args()
    train(args.dataset, args.output, device=args.device, epochs=args.epochs,
          batch_size=args.batch_size, learning_rate=args.learning_rate,
          seed=args.seed, threads=args.threads)
