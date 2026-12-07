"""Render numerical-agreement examples without assigning visual-quality labels."""

import io
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

root = Path(__file__).resolve().parent
model = json.loads((root.parent / "assets/figures/mixfusion/reproduce/model-results-v2.json").read_text())
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12})
fig, axes = plt.subplots(2, 3, figsize=(12.5, 9))
fig.suptitle("Paired outputs and numerical agreement", fontsize=20, fontweight="bold", y=.99)
for row, (scenario, label) in enumerate([
    ("mixed", "512 × 512 · mixed batch"),
    ("homogeneous", "768 × 768 · same-resolution batch"),
]):
    images = [np.asarray(Image.open(root / "inputs" / f"{scenario}-0-{mode}.png")).astype(float) / 255
              for mode in ("dense", "mixfusion")]
    psnr = next(s for s in model["scenarios"] if s["name"] == scenario)["images"][0]["psnr_db"]
    for column, pixels in enumerate([*images, np.clip(abs(images[0] - images[1]) * 4, 0, 1)]):
        axes[row, column].imshow(pixels)
        axes[row, column].axis("off")
        axes[row, column].set_title(["Dense", "MixFusion", "Absolute RGB difference ×4"][column],
                                    fontsize=13, color="#2563eb")
    axes[row, 0].text(0, -.045, label, transform=axes[row, 0].transAxes, fontsize=11)
    axes[row, 1].text(0, -.045, f"PSNR {psnr:.2f} dB", transform=axes[row, 1].transAxes,
                      fontsize=11, color="#374151")
fig.text(.5, .025,
         "Same prompt and initial latent within each row · 20 steps · BF16 · true CFG 4.0\n"
         "PSNR uses float decoded RGB before PNG quantization. Difference panels are display aids.",
         ha="center", color="#6b7280", fontsize=10)
fig.subplots_adjust(top=.91, bottom=.10, hspace=.24, wspace=.08)
buffer = io.BytesIO()
fig.savefig(buffer, format="png", dpi=150, facecolor="white")
buffer.seek(0)
rendered = Image.open(buffer).convert("RGBA")
path = root / "quality-pairs.webp"
rendered.save(path, lossless=True, method=6)
assert Image.open(path).convert("RGBA").tobytes() == rendered.tobytes()
print("Saved lossless WebP with identical rendered pixels:", path.stat().st_size)
