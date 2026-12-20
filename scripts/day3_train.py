"""Overfit a fixed pair of training patches and verify CPU checkpoint reload."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
from time import perf_counter

import numpy as np
from PIL import Image
import torch

from ml.restoration import RestorationUNet, load_checkpoint


def load_patch(path: Path) -> torch.Tensor:
    with Image.open(path) as image:
        if image.mode != "L" or image.size != (128, 128):
            raise ValueError(f"Expected a 128 × 128 grayscale patch: {path}")
        return torch.from_numpy(np.array(image, dtype=np.float32) / 255).unsqueeze(0)


def run(dataset: Path, output: Path, device: str, steps: int, seed: int, threads: int) -> dict:
    if steps <= 5 or threads < 1:
        raise ValueError("Use at least six steps and one CPU thread")
    if device == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA was requested but is unavailable")
    manifest = dataset / "train_patches.jsonl"
    manifest_bytes = manifest.read_bytes()
    by_source = {}
    for line in manifest_bytes.splitlines():
        patch = json.loads(line)
        if patch["split"] != "train":
            raise ValueError("Expected a training-only patch manifest")
        by_source.setdefault(patch["source_id"], patch)
    if len(by_source) < 2:
        raise ValueError("The smoke run requires patches from two source pages")
    patches = list(by_source.values())[:2]
    inputs = torch.stack([load_patch(dataset / p["degraded_path"]) for p in patches])
    targets = torch.stack([load_patch(dataset / p["clean_path"]) for p in patches])
    torch.set_num_threads(threads)
    torch.manual_seed(seed)
    cuda = device == "cuda"
    if cuda:
        torch.cuda.reset_peak_memory_stats()
    model = RestorationUNet().to(device)
    x, y = inputs.to(device), targets.to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.001)
    loss_fn = torch.nn.L1Loss()
    losses, durations = [], []
    with torch.inference_mode():
        initial = loss_fn(model(x), y).item()
    for _ in range(steps):
        start = perf_counter()
        optimizer.zero_grad(set_to_none=True)
        loss = loss_fn(model(x), y)
        loss.backward()
        optimizer.step()
        if cuda:
            torch.cuda.synchronize()
        durations.append(perf_counter() - start)
        losses.append(loss.item())
    with torch.inference_mode():
        prediction = model.eval()(x)
        final = loss_fn(prediction, y).item()
    if not (initial > 0 and final <= initial * 0.75):
        raise RuntimeError(f"Fixed-batch L1 must drop by at least 25% ({initial:.5f} to {final:.5f})")

    output.mkdir(parents=True, exist_ok=True)
    checkpoint = output / f"smoke-{device}.pt"
    torch.save({
        "schema_version": 1,
        "architecture": "residual-unet",
        "widths": list(model.widths),
        "model_state": model.state_dict(),
        "patch_size": 128,
        "seed": seed,
        "steps": steps,
    }, checkpoint)
    with torch.inference_mode():
        restored = load_checkpoint(checkpoint)(inputs)
        torch.testing.assert_close(restored, prediction.cpu(), atol=1e-5, rtol=1e-4)
    step_seconds = median(durations[5:])
    report = {
        "device": device,
        "gpu": torch.cuda.get_device_name() if cuda else None,
        "cpu_threads": threads,
        "torch": str(torch.__version__),
        "seed": seed,
        "manifest_sha256": sha256(manifest_bytes).hexdigest(),
        "patches": [p["patch_id"] for p in patches],
        "parameters": sum(p.numel() for p in model.parameters()),
        "batch_size": len(patches),
        "learning_rate": optimizer.param_groups[0]["lr"],
        "steps": steps,
        "initial_l1": initial,
        "final_l1": final,
        "step_losses": losses,
        "median_step_ms_after_warmup": step_seconds * 1000,
        "patches_per_second": len(patches) / step_seconds,
        "cuda_peak_allocated_mib": torch.cuda.max_memory_allocated() / 2**20 if cuda else None,
        "cuda_peak_reserved_mib": torch.cuda.max_memory_reserved() / 2**20 if cuda else None,
        "checkpoint": str(checkpoint),
        "checkpoint_sha256": sha256(checkpoint.read_bytes()).hexdigest(),
        "cpu_reload_passed": True,
    }
    (output / f"smoke-{device}.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=Path("artifacts/day2"))
    parser.add_argument("--output", type=Path, default=Path("artifacts/day3"))
    parser.add_argument("--device", choices=("cpu", "cuda"), required=True)
    parser.add_argument("--steps", type=int, default=120)
    parser.add_argument("--seed", type=int, default=1729)
    parser.add_argument("--threads", type=int, default=4)
    args = parser.parse_args()
    summary = run(args.dataset, args.output, args.device, args.steps, args.seed, args.threads)
    print(json.dumps({key: value for key, value in summary.items() if key != "step_losses"}, indent=2))
