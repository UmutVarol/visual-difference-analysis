# Visual Difference Analysis

A small tool that compares two screenshots of the same web page, one taken **before** an update and
one taken **after** it, and draws a red box around every area that changed.

**Ceng376 Image Processing — course project**

| Student | Student ID |
|---|---|
| Muhammed Umut Varol | 220218040 |
| Zeynep Özdemir | 220218038 |

| Document | Link |
|---|---|
| Project report | [Read online](docs/REPORT.md) · [PDF](docs/report.pdf) |
| Presentation (5 slides) | [PDF](docs/presentation.pdf) · [PowerPoint](docs/presentation.pptx) |
| Development log | [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md) |

## Result

| Earlier version | Updated version |
|---|---|
| ![Earlier version](samples/before.png) | ![Updated version](samples/after.png) |

**Detected differences: 6 changes, 6 boxes**

![Detected differences](samples/result.png)

## Contents

- [The problem](#the-problem)
- [How it works](#how-it-works)
- [Getting started](#getting-started)
- [Using the tool](#using-the-tool)
- [Project structure](#project-structure)
- [Test results](#test-results)
- [Limitations](#limitations)
- [Technologies](#technologies)

## The problem

When a website is updated, buttons can move, text can overflow and colors can change by accident.
Comparing the old and the new page by eye is slow, and a single changed digit is easy to miss.

This tool finds the changed areas automatically. It does not decide whether a change is good or
bad: the reviewer looks at each box and decides whether it is a **defect** or an **intended update**.
This approach is called *visual regression testing*.

## How it works

For the computer, an image is a grid of numbers: every pixel has a blue, a green and a red value from
0 to 255. The tool compares these numbers in five steps. The pictures show the price that changed
from $14.50 to $24.90.

| Step | What happens | OpenCV function | Result |
|---|---|---|---|
| 1. Pixel difference | Subtract the two images pixel by pixel. Black means "same". | `cv2.absdiff` | ![Step 1](docs/images/card_step1.png) |
| 2. Threshold | A difference above 10 becomes white (changed), the rest black. | `cv2.threshold` | ![Step 2](docs/images/card_step2.png) |
| 3. Morphology | Close small gaps, so the changed digits become one region. | `cv2.morphologyEx` | ![Step 3](docs/images/card_step3.png) |
| 4. Contours | Find the outline of every white region. | `cv2.findContours` | ![Step 4](docs/images/card_step4.png) |
| 5. Bounding box | Draw the smallest rectangle around each outline. | `cv2.boundingRect` | ![Step 5](docs/images/card_step5.png) |

Two decisions make the result reliable:

- **We compare colors, not gray.** Dark red and dark green become the same gray value (59), so a
  grayscale comparison misses that change completely. We compare blue, green and red separately.
- **We merge pieces that belong together.** Without step 3, the six changes in the sample are split
  into nine boxes. With a 25 × 25 pixel kernel, every change gets exactly one box.

The [report](docs/REPORT.md) explains each step and decision in more detail.

## Getting started

You need Python **3.12 or newer**.

```bash
git clone https://github.com/UmutVarol/visual-difference-analysis.git
cd visual-difference-analysis
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/streamlit run app.py
```

On Windows, use `python` instead of `python3` and `.venv\Scripts\` instead of `.venv/bin/`.

The page opens in the browser, usually at http://localhost:8501. The tool runs on your own computer;
the images are not sent anywhere and nothing is stored.

## Using the tool

1. Upload the old screenshot to **Earlier version** and the new one to **Updated version**.
   To try it, use [`samples/before.png`](samples/before.png) and [`samples/after.png`](samples/after.png).
2. The page shows the number of changed areas and three images side by side: the earlier version, the
   updated version, and the updated version with the changes boxed.

![User interface](docs/images/ui_screenshot.png)

For the best result:

- Take both screenshots in the same browser, with the same window size and zoom level.
- Prefer PNG. JPEG also works, but its compression makes the boxes slightly larger.
- Changes that are less than about 25 pixels apart are merged into one box.

## Project structure

```
visual-difference-analysis/
├── app.py               User interface (Streamlit): upload, messages, result images
├── visual_diff.py       Image processing: the five steps, one function per task
├── requirements.txt     Exact library versions
├── samples/             Sample pair: two web pages, their screenshots and the result
└── docs/
    ├── REPORT.md        Project report (also as report.pdf)
    ├── presentation.*   Presentation as PDF and PowerPoint, and the HTML source of the PDF
    ├── DEVELOPMENT.md   Development phases and decisions
    └── images/          Figures used in the documents
```

The image processing and the user interface are kept in separate files, so `visual_diff.py` can be
read, tested and reused without the web page.

## Test results

| Test | Result |
|---|---|
| Sample pair with 6 known changes | 6 of 6 found, 0 false boxes |
| Same image compared with itself | 0 boxes |
| Two separate screenshots of the same page | 0 boxes |
| Processing time, 1280 × 800 | about 10–20 ms |
| Processing time, full page of 1920 × 6000 | about 120 ms |
| Images of different sizes, or a broken file | clear error message, no crash |

## Limitations

- Both screenshots must have the **same width and height**.
- The tool compares pixels at the same position. If content moves down, everything that moved is marked.
- After a complete redesign, most changes merge into one large box. The tool is meant for finding
  small, unexpected changes.
- It shows **where** something changed, not **what** changed. It does not read text.

## Technologies

| Technology | Purpose |
|---|---|
| Python | Programming language |
| OpenCV | Difference, threshold, morphology, contours, bounding boxes |
| NumPy | Images as arrays of numbers |
| Streamlit | Web user interface |
| Visual Studio Code | Development environment |
| Git / GitHub | Version control and collaboration |
