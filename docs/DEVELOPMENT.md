# Development log

This page shows how the project was built, step by step, and why the main decisions were made.
The finished method is described in the [project report](REPORT.md).

## Goal and scope

Compare an earlier and an updated screenshot of the same web page and mark the changed areas with
bounding boxes. The user decides whether each change is a defect or an intended update.

- The user selects two screenshots with **identical dimensions**.
- Pipeline: pixel differencing → thresholding → morphology → contours → bounding boxes.
- The result shows three images: earlier version, updated version, detected differences.
- No database or server is needed. Two images are loaded, processed in memory and shown.

## Phases

| Phase | Date | What was built |
|---|---|---|
| 0. Environment | 2 Nov 2026 | Git repository, virtual environment, fixed library versions in `requirements.txt` |
| 1. Loading images | 2 Nov 2026 | `load_image`, `check_same_size` and the first sample pair |
| 2. Difference and threshold | 8 Nov 2026 | `difference_map`, `threshold_mask` |
| 3. Morphology, contours, boxes | 20 Nov 2026 | `merge_regions`, `find_boxes`, `detect_differences`, `draw_boxes` |
| 4. User interface | 16 Dec 2026 | `app.py`: two uploads, three result images, clear error messages |
| 5. Final check | 18 Dec 2026 | Installation from an empty folder, tests on browser screenshots, usage guide |
| 6. Report and presentation | 18 Dec 2026 | `REPORT.md`, 5-slide presentation, figures |
| 7. New sample pair | 23 Dec 2026 | Coffee shop page with six known changes; all results measured again |

## Main decisions

| Decision | Reason |
|---|---|
| Compare the B, G and R channels separately | In grayscale, dark red and dark green have the same value (59), so a real color change was missed: 0 changed pixels instead of 499. |
| Use `cv2.absdiff` | Plain subtraction of 8-bit values wraps around (5 − 10 = 251) and looks like a huge change. |
| Low threshold (10) | Unchanged pixels in screenshots taken under the same conditions are identical, so a low threshold catches small changes without false alarms. |
| Closing instead of dilation | Both merge nearby pieces, but closing keeps the outer edge in place, so the boxes stay tight. |
| 25 × 25 kernel | The smallest tested size that gives one box per change: 9 boxes without morphology, 7 with sizes 5–23, 6 with 25. |
| No filter for small areas | A single changed digit is small, but it matters. |
| Image processing and interface in separate files | Each file has one job and is easier to read and test. |

## Checks

- **Clean installation:** the repository was cloned into an empty folder and installed by following
  the README. The application started without errors.
- **Sample pair:** 6 of 6 changes found, no false boxes, and all 11,904 changed pixels are inside the boxes.
- **Same image twice, and two separate screenshots of the same page:** 0 boxes.
- **JPEG, quality 75:** still 6 boxes, up to about 10 pixels larger.
- **Second page with a footer moved by 14 pixels:** 3 boxes (title, price with button, footer).
- **Speed:** about 10–20 ms for 1280 × 800, and about 120 ms for 1920 × 6000.
- **Wrong input:** different sizes and broken files give a clear error message.

The first sample pair (phases 1–6) was a drawn dashboard with five changes. It was replaced in phase 7;
the numbers on this page belong to the current pair.
