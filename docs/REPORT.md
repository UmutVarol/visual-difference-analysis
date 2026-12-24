# Visual Difference Analysis — Project Report

**Visual regression testing with classical image processing**

- **Course:** Ceng376 — Image Processing
- **Students:** Muhammed Umut Varol (220218040) · Zeynep Özdemir (220218038)
- **Repository:** https://github.com/UmutVarol/visual-difference-analysis
- **Date:** December 2026

---

## 1. Introduction

When a website is updated, things can change that nobody meant to change: a button moves, a
text overflows, a color is different, a number is wrong. Before a new version is released,
someone usually compares the old and the new page by eye. This is slow, tiring and unreliable:
a single changed digit or a slightly different shade of a button is easy to miss.

This project builds a small tool that does this comparison automatically. The user gives it two
screenshots of the same web page, one taken **before** the update and one taken **after** it.
The tool finds every area that changed and draws a red **bounding box** (a rectangle) around it.
This idea is called **visual regression testing**: checking that a new version does not look
different in places where it should not.

The tool does not decide whether a change is good or bad. It points at the changed areas, and
the person reviewing the page decides whether each one is a **defect** or an **intended update**.

## 2. Objectives

- Make visual changes easy to spot and support the review process.
- Detect **every** change, including small ones such as a single digit or a color change.
- Give the result quickly (in a fraction of a second).
- Apply basic image processing methods from the course to a practical software problem.
- Provide a simple, working user interface.

**Scope of the first version:** the two screenshots must have identical dimensions. No database
or user accounts are needed; the tool works on the two images it is given.

## 3. Background: how a computer sees an image

A digital image is a grid of small squares called **pixels**. Our sample screenshots are
1280 pixels wide and 800 pixels high, about one million pixels.

Each pixel stores its color as three numbers: how much **blue**, **green** and **red** light it
has, each from 0 (none) to 255 (full). OpenCV stores them in this order (B, G, R). So for the
computer an image is simply a large table of numbers with shape *height × width × 3*. In Python
we keep this table in a **NumPy array**, which lets us do math on all pixels at once instead of
looping over them one by one.

This is the key idea of the project: if we can describe images as numbers, then "what changed?"
becomes "which numbers are different?".

## 4. Method

The tool runs the same five steps on every pair of images:

```
Pixel differencing → Thresholding → Morphology → Contours → Bounding boxes
```

The figures below use the sample pair in `samples/`: two screenshots of a small coffee shop page
that we wrote for this project. The updated version contains six known changes:

1. The number in the cart changed from 2 to 3.
2. The "Shop coffee" button changed from red to green.
3. The "NEW" badge was removed from the first product.
4. A "NEW" badge was added to the third product.
5. The price of the first product changed from $14.50 to $24.90.
6. The text "Last 5 bags" changed from dark red to dark green.

| Earlier version (crop) | Updated version (crop) |
|---|---|
| ![Earlier](images/step1_before.png) | ![Updated](images/step1_after.png) |

### 4.1 Loading and checking the images

Both files are read into arrays with `cv2.imdecode`. We always ask for three color channels, so a
PNG with transparency or a grayscale image is turned into the same B, G, R form. If a file is
empty or is not an image, the user sees a clear error message. If the two images do not have the
same width and height, the comparison stops with a message that shows both sizes.

### 4.2 Step 1 — Pixel differencing

For every pixel we compute how much each color channel changed:

```
difference = | after − before |      (for B, G and R separately)
```

We use `cv2.absdiff` for this. Normal subtraction does not work on 8-bit image values: the
numbers can only be 0–255, so 5 − 10 does not give −5 but wraps around to 251, which would look
like a huge change. `absdiff` returns the absolute (positive) difference instead.

Then, for each pixel, we keep the **largest** of the three channel differences. The result is one
"how much did this pixel change?" value per pixel. Black means *identical*; brighter means *more
change*.

![Difference map](images/step2_difference.png)

*Difference map (brightened for display). Only the changed areas are not black.*

**Why not convert to grayscale first?** Many tutorials convert both images to gray before
comparing. We found that this hides some color changes. The "Last 5 bags" text changed from dark
red (B, G, R = 0, 0, 196) to dark green (0, 100, 0). OpenCV's gray conversion turns **both**
colors into the same gray value, **59**, so the change disappears completely:

| Before | After | Changed pixels with grayscale | Changed pixels with color channels |
|---|---|---|---|
| ![](images/gray_before.png) | ![](images/gray_after.png) | ![](images/gray_mask_grayscale.png) | ![](images/gray_mask_color.png) |
| | | **0 pixels** | **499 pixels** |

Comparing the three color channels separately catches this change.

### 4.3 Step 2 — Thresholding

The difference map has values from 0 to 255. We need a clear yes/no answer for every pixel, so we
apply a **threshold** with `cv2.threshold`: a pixel whose difference is above **10** becomes
white (*changed*), everything else becomes black (*unchanged*). The result is called a
**binary mask**.

![Threshold mask](images/step3_threshold.png)

*Binary mask: white = changed pixel.*

The threshold is low on purpose. When both screenshots are taken in the same browser, with the
same window size and zoom, the unchanged pixels are **exactly** identical (difference 0). A low
threshold therefore does not create false alarms, and it lets us catch even a very small color
change.

Notice that only the digits that really changed are white. In $14.50 → $24.90 the "4" and the
last "0" are the same in both images, so they stay black.

### 4.4 Step 3 — Morphology (merging nearby pixels)

After thresholding, one change is often split into several white pieces. For example, the two
changed digits of the price are separate pieces, with the unchanged "4" between them. If we drew
a box around every piece, one change would get several boxes.

**Morphology** means changing the shape of the white areas. We use an operation called
**closing** (`cv2.morphologyEx` with `MORPH_CLOSE`). Closing first grows the white areas
(*dilation*) so that nearby pieces touch, and then shrinks them back (*erosion*). Gaps smaller
than the 25 × 25 pixel "brush" (the **kernel**) are filled, but the outer edge returns to where
it was, so the boxes stay tight around the change.

![After morphology](images/step4_morphology.png)

*After closing: the changed digits of the price form one solid region.*

We chose the kernel size by testing:

| Kernel size | Number of boxes on the sample pair | Result |
|---|---|---|
| no morphology | 9 | several changes are split into pieces |
| 5 – 23 | 7 | the price is still split in two |
| **25** | **6** | **one box per change** |

We also compared closing with plain dilation. Dilation alone also merges the pieces, but the
boxes become larger than the actual change. Closing gives tighter boxes.

### 4.5 Step 4 — Contours

A **contour** is the outline of a white region. `cv2.findContours` walks around the edge of every
white region in the mask and returns its outline. We ask only for the outer outlines
(`RETR_EXTERNAL`), because holes inside a region are not separate changes.

![Contours](images/step5_contours.png)

*Each red outline is one changed region.*

### 4.6 Step 5 — Bounding boxes

For every contour, `cv2.boundingRect` gives the smallest upright rectangle that contains it:
its top-left corner (x, y), width and height. The boxes are sorted from top to bottom and drawn
in red on a copy of the updated screenshot with `cv2.rectangle`.

![Bounding boxes](images/step5_boxes.png)

*Final result: one box for every change. (The other two changes, the button and
the cart number, are outside this crop; see `samples/result.png`.)*

The price box shows both effects: the last "0" is outside the box because it did not change, while
the unchanged "4" is inside because closing joined the changed digits on both sides of it.

## 5. Implementation

### 5.1 Technologies

| Technology | Version | Purpose |
|---|---|---|
| Python | 3.12+ (developed with 3.13) | programming language |
| OpenCV (`opencv-python`) | 4.14 | image decoding, differencing, thresholding, morphology, contours, drawing |
| NumPy | 2.5 | images as arrays; per-pixel math |
| Streamlit | 1.66 | web user interface |
| Visual Studio Code | — | development environment |
| Git / GitHub | — | version control and collaboration |

### 5.2 Project structure

```
visual-difference-analysis/
├── app.py              Streamlit user interface
├── visual_diff.py      image-processing functions (the five steps)
├── requirements.txt    exact library versions
├── samples/
│   ├── before.html, after.html   the two versions of the sample page
│   ├── before.png      screenshot of the earlier version
│   ├── after.png       screenshot of the updated version (six known changes)
│   └── result.png      detected differences
└── docs/
    ├── REPORT.md         this report (report.pdf is the same report as PDF)
    ├── presentation.pdf  5-slide presentation (also as presentation.pptx; source: presentation.html)
    ├── DEVELOPMENT.md    development phases and decisions
    └── images/           figures used in the report and the presentation
```

The image processing and the user interface are kept in separate files. `visual_diff.py` knows
nothing about the web page, so it can be tested and reused on its own; `app.py` only handles
uploads and display.

### 5.3 Main functions (`visual_diff.py`)

| Function | What it does |
|---|---|
| `load_image(data)` | turns the bytes of an uploaded file into a B, G, R array; raises an error for empty or broken files |
| `check_same_size(before, after)` | raises an error with both sizes if the images differ in size |
| `difference_map(before, after)` | step 1: `absdiff` per channel, keeps the largest channel difference |
| `threshold_mask(diff)` | step 2: pixels with difference above 10 become 255 (changed), others 0 |
| `merge_regions(mask)` | step 3: morphological closing with a 25 × 25 kernel |
| `find_boxes(mask)` | steps 4–5: outer contours → bounding rectangles, sorted top to bottom |
| `detect_differences(before, after)` | runs the whole pipeline and returns the list of boxes |
| `draw_boxes(image, boxes)` | draws a red rectangle for each box on a copy of the image |

The two tuning values, `DIFF_THRESHOLD = 10` and `MERGE_KERNEL_SIZE = 25`, are named constants at
the top of the file with a comment explaining each.

### 5.4 User interface (`app.py`)

![User interface](images/ui_screenshot.png)

The interface has two upload fields, **Earlier version** and **Updated version**, which accept
PNG and JPG files. When both files are uploaded, the page shows:

- a message with the number of changed areas found (or "No differences found."),
- three images side by side: the earlier version, the updated version, and the updated version
  with the detected differences boxed.

Errors are shown in a red message instead of crashing: a file that cannot be read as an image
(with its file name), and two images of different sizes (with both sizes). One detail: OpenCV
stores colors as B, G, R, but the browser expects R, G, B. The images are converted before they
are displayed; otherwise the orange badge would appear blue.

## 6. Results

### 6.1 Sample screenshots

| Test | Result |
|---|---|
| Sample pair (6 known changes) | **6 of 6** changes found, **0** false boxes |
| Same image compared with itself | 0 boxes ("No differences found.") |
| Processing time, 1280 × 800 | about 10–20 ms |
| Processing time, full-page 1920 × 6000 | about 120 ms |
| Same pair saved as JPEG (quality 75) | still 6 boxes, up to about 10 pixels larger |
| Images of different sizes | clear error message, no crash |
| Broken or empty file | clear error message with the file name, no crash |

After thresholding, 11,904 pixels were marked as changed, and every one of them was inside the six
boxes. Not a single pixel outside them was marked.

### 6.2 A second page: moved content

In the sample pair everything stays in its place. To see what happens when something moves, we
wrote a second web page and took two screenshots of it with Google Chrome at the same window size.
In the updated version we changed the campaign title, the price, the button color, and moved the
footer 14 pixels down.

| Earlier version | Updated version |
|---|---|
| ![](images/webpage_before.png) | ![](images/webpage_after.png) |

![Second page result](images/webpage_result.png)

- The changed title word is boxed.
- The new price and the new button color are boxed together. They are less than 25 pixels apart,
  so the morphology step merges them into one region.
- The footer that moved down is boxed: when something moves, its pixels change in both the old
  and the new place.
- Two separate screenshots of the **same** page gave **0** boxes. Anti-aliased (smoothed) text
  produced no noise, because Chrome draws the same page in exactly the same way each time.

### 6.3 Reproducing the results

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/streamlit run app.py   # open the interface, upload samples/before.png and samples/after.png
```

The sample screenshots were taken with Google Chrome from `samples/before.html` and
`samples/after.html`, in a window of 1280 × 800 pixels. On another computer the fonts may look
different, but both pages change together, so the comparison works the same way.

We also cloned the repository into an empty folder and followed the README from the beginning.
The installation and the interface worked without errors.

## 7. Limitations

- **Same size only.** The two screenshots must have identical dimensions. Pages of different
  lengths cannot be compared yet.
- **Same conditions.** Both screenshots should come from the same browser, window size and zoom
  level. Otherwise text edges are drawn slightly differently and small false changes can appear.
- **Movement marks large areas.** If a block moves, everything that moved is marked as changed,
  even if its content is the same.
- **Dynamic content.** Clocks, ads, animations or random images change between any two
  screenshots and will be marked.
- **Where, not what.** The tool shows where something changed. It does not read the text or name
  the color (that would need OCR or extra analysis), and it does not decide whether a change is a
  defect. That decision stays with the reviewer.
- **JPEG compression** slightly enlarges the boxes; PNG gives the most precise result.

## 8. Future work

- Align screenshots of different sizes before comparing them.
- Let the user mark areas to ignore (for example, a clock or an advertisement).
- Compare a whole set of pages at once and produce a summary report.

## 9. Conclusion

We built a working visual regression testing tool using only classical image processing:
pixel differencing, thresholding, morphological closing, contour detection and bounding boxes.
With two decisions, comparing the color channels separately instead of in grayscale and using
closing with a 25 × 25 kernel, the tool found every change in our tests. This included a color
change that a grayscale comparison misses completely. No false boxes appeared, and each result
took a fraction of a second. The Streamlit interface makes the tool easy to use: upload two
screenshots and see the changed areas immediately. The project showed us how the basic operations
from the course solve a real problem in software testing.

## 10. References

1. OpenCV documentation — Image arithmetic, thresholding, morphological transformations and
   contours: https://docs.opencv.org/4.x/
2. NumPy documentation: https://numpy.org/doc/
3. Streamlit documentation: https://docs.streamlit.io/
4. R. C. Gonzalez and R. E. Woods, *Digital Image Processing*, Pearson — chapters on
   thresholding and morphological image processing.
