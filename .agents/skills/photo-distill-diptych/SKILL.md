---
name: photo-distill-diptych
description: Use when a user gives one photograph and wants a Xiaohongshu-ready vertical before/after composition, with the original above and a photo-distilled or abstract version below, including requests such as 上下拼、原图加处理图、3:4 对照图、照片蒸馏双联画.
---

# Photo Distill Diptych

## Overview

Create one vertical 3:4 comparison: faithful original above, distilled artwork below. Adapt only the crop position and processed panel's whitespace.

**REQUIRED SUB-SKILL:** Use `photo-distill` when the lower artwork does not already exist. Do not replace that workflow with pixel filters, style transfer, or AI image generation.

## Workflow

1. Inspect the source photograph and identify the subject-safe vertical crop center.
2. If no processed artwork exists, use `photo-distill` to create it. Follow its element-selection, sampling, preview, and approval rules.
3. Inspect both images. Treat the original as immutable pixels and the processed artwork as reflowable layout material.
4. Create a preview with `scripts/compose_diptych.py`.
5. Verify the contract. Make one targeted layout correction if needed, then deliver and ask what to adjust.
6. After approval, rerun at final size and report the saved path.

## Layout Contract

| Item | Default |
|---|---|
| Canvas | `1242 × 1656` RGB, vertical `3:4` |
| Split | `828px`: original above, processed below |
| Original | proportional `cover`; crop by translation only |
| Processed | proportional `contain` on its sampled background |
| Divider | `6px`, using the processed artwork's sampled accent |
| Text | none beyond text already present in the processed artwork |

If long whitespace makes the lower artwork unreadable, visually select one or two full-width content bands and compact them with `--processed-bands`. Reflow only the abstract panel; never stretch the original.

## Command

```bash
python3 scripts/compose_diptych.py ORIGINAL PROCESSED OUTPUT.jpg \
  --photo-center-y 0.50 \
  --divider-color '#244e95'
```

For a processed poster whose key marks occupy separated vertical regions:

```bash
python3 scripts/compose_diptych.py ORIGINAL PROCESSED OUTPUT.jpg \
  --photo-center-y 0.47 \
  --processed-bands '95:875,900:1510' \
  --divider-color '#244e95'
```

Run `python3 scripts/compose_diptych.py --help` for optional dimensions and divider controls.

## Verification

- Confirm exact output size `1242 × 1656` and width:height `3:4`.
- Confirm the original is above and the processed artwork is below.
- Confirm faces and decisive subjects are not cut or stretched.
- Confirm the lower panel's key marks remain visible at phone-thumbnail size.
- Confirm no AI redraw, invented text, logo, watermark, frame, shadow, or sticker entered the original.

## Common Mistakes

| Mistake | Correction |
|---|---|
| Calling `4:3` landscape for a Xiaohongshu vertical post | Use vertical `3:4`, `1242 × 1656`, unless the user explicitly requests landscape. |
| Replacing photo distillation with blur, outline, or color-block filters | Invoke `photo-distill`; the lower panel is a relationship-based redraw. |
| Squashing both images to fill equal halves | Crop the original proportionally; reflow only selected bands of the abstract panel. |
| Adding a title or decorative template | Keep the diptych silent and let the two images carry the comparison. |
