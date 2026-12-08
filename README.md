---
title: Shuttle Stop Crowd Ranking
emoji: 🚌
colorFrom: blue
colorTo: green
sdk: static
app_file: index.html
pinned: false
---

# Shuttle Stop Crowd Ranking — Merge Sort

## Chosen Problem

Campus has one extra shuttle and several stops with different numbers of people waiting.
The app ranks the stops from **most to least crowded** so the extra shuttle can be sent
to the stop that needs it most (Problem Idea 2: Shuttle Stop Crowd Ranking).

## Chosen Algorithm: Merge Sort

**Why it fits this problem**

- It always runs in **O(n log n)** time, whatever order the stops are entered in.
  Quick Sort can fall to O(n²) when the data is already ordered or has many repeated
  values, and crowd counts often repeat (several stops with 30 people).
- It is **stable**: two stops with the same crowd count stay in the order the user
  entered them, so ties are broken in a predictable, explainable way.
- Its "split in half → sort each half → merge" pattern is easy to show visually.

**Preconditions:** none on the order of the data (the input does not need to be sorted).
Every crowd count must be a whole number from 0 to 10,000, and there must be 1–20 stops.
The app checks this in `parse_input()` and shows a clear error message otherwise.

**What the user sees during the simulation**

| Colour | Meaning |
| --- | --- |
| 🟦 Blue | the left half of the part being split or merged |
| 🟧 Orange | the right half |
| 🟥 Red | the two stops being compared right now |
| 🟩 Green | stops already merged into the correct order |
| ⬜ Grey | stops not involved in this step |

Each step also has a sentence explaining it, for example
*"Compare ARC (55) with Leonard Hall (30): 55 >= 30, so ARC goes next."*

The sort is written by hand in `sorting.py`. It does **not** use `sorted()`, `list.sort()`
or any library sorting function (`sorted()` is used only in the tests, to check answers).

## Demo

<!-- Replace with your own screenshot(s) / GIF after deploying -->
![Demo screenshot](screenshots/demo.webp)

## Problem Breakdown & Computational Thinking

### Flowchart

```mermaid
flowchart TD
    A([Start]) --> B[/User types stops or clicks Generate random stops/]
    B --> C[User clicks Sort with Merge Sort]
    C --> D{Input valid?}
    D -- No --> E[/Show error message/] --> B
    D -- Yes --> F{Range has more than 1 stop?}
    F -- No --> G[Base case: already sorted]
    F -- Yes --> H[Split range into left and right halves]
    H --> I[Recursively sort left half]
    I --> J[Recursively sort right half]
    J --> K[Merge: compare front stops, take the larger crowd, repeat]
    K --> L[Save a frame for every split, comparison and merge]
    G --> M{All ranges merged?}
    L --> M
    M -- No --> F
    M -- Yes --> N[/Show ranking table + where to send the shuttle/]
    N --> O[/User steps through frames with Previous, Next, slider/]
    O --> P([End])
```

### The four pillars

- **Decomposition**
  1. Read and validate the user's input (`parse_input`).
  2. Split the list into halves until each part has one stop (base case).
  3. Merge two sorted halves by repeatedly comparing their front stops.
  4. Record a frame after every split, comparison and merge.
  5. Draw the chosen frame and the final ranking in the GUI.
- **Pattern recognition**
  - The same *split → sort → merge* step repeats at every level of recursion.
  - Merging always repeats one action: compare the two front stops, move the one with the
    larger crowd into the result, then move that half's pointer forward.
  - The list halves each level, so there are about log₂ n levels and n stops are merged
    per level → O(n log n).
- **Abstraction**
  - *Shown:* each stop's name and crowd count as a bar, which half each stop belongs to,
    the two stops being compared, what is already merged, and a one-sentence explanation.
  - *Hidden:* recursion depth, the call stack, temporary lists, pointer variables `i` and `j`,
    and the stop's internal `order` field (only used to keep ties stable).
- **Algorithm design (input → process → output)**
  - *Input:* a text box with one `Stop name, crowd count` per line (or random data).
    Data type: a Python list of `Stop` records (`name: str`, `crowd: int`, `order: int`).
  - *Process:* validate → Merge Sort in descending order of `crowd` → list of frames.
  - *Output:* step-by-step bar animation, a ranking table, and a sentence saying which
    stop should get the extra shuttle (with a note if there is a tie).

## Steps to Run (local)

```bash
git clone https://github.com/lyz20060803-boop/shuttle-crowd-ranking.git
cd shuttle-crowd-ranking
pip install -r requirements.txt
python app.py            # then open http://localhost:7860 in your browser
python -m unittest -v    # run the tests
```

Files: `app.py` (Gradio interface), `sorting.py` (Merge Sort, validation, drawing),
`test_sorting.py` (tests), `requirements.txt`, `.python-version` (Python 3.12 for Render),
`index.html` (Gradio-Lite page for the optional Hugging Face copy).
Data is typed by the user or generated randomly in the app, so there is no data folder.

## Render Link

**Live app:** https://shuttle-crowd-ranking.onrender.com

Deployed as a free Render Web Service (Build Command `pip install -r requirements.txt`,
Start Command `python app.py`). The app listens on `0.0.0.0` and the port Render gives in
the `PORT` environment variable. The free instance sleeps when unused, so the first visit
can take up to about a minute to wake up.

Extra copy (optional): the same app also runs on Hugging Face as a free Static Space using
[Gradio-Lite](https://www.gradio.app/guides/gradio-lite) (`index.html`):
https://huggingface.co/spaces/Bryce278/shuttle-crowd-ranking

## Testing

Automated tests are in `test_sorting.py` (17 tests, all passing). Every sorting test
compares my Merge Sort's result with Python's `sorted()`.

| Test | Input | Expected | Actual |
| --- | --- | --- | --- |
| Typical | 5 stops, different counts | most → least crowded | ✅ correct |
| One stop | `Only, 10` | same single stop, no splits | ✅ correct |
| Two stops | `A, 1` / `B, 2` | B then A | ✅ correct |
| Already sorted | 50, 40, 30, 20 | unchanged | ✅ correct |
| Reverse order | 1, 2, 3, 4, 5 | 5, 4, 3, 2, 1 | ✅ correct |
| All equal | A, B, C, D all 7 | A, B, C, D (stable) | ✅ correct |
| Ties | A5, B9, C5, D9, E5 | B, D, A, C, E | ✅ correct |
| Zero crowd | 0, 3, 0 | 3, 0, 0 | ✅ correct |
| 300 random lists | 1–20 stops, counts 0–10 | same as `sorted()` | ✅ correct |
| Animation frames | any list | every frame shows each stop exactly once | ✅ correct |
| Efficiency | 16 stops | ≤ n log₂ n = 64 comparisons | ✅ correct |
| Empty input | (blank) | error message | ✅ error shown |
| Missing comma | `Stauffer 42` | error message | ✅ error shown |
| No name | `, 5` | error message | ✅ error shown |
| Not a number | `Stauffer, many` / `4.5` | error message | ✅ error shown |
| Negative | `Stauffer, -3` | error message | ✅ error shown |
| Too large | `Stauffer, 999999` | error message | ✅ error shown |
| Too many stops | 21 lines | error message | ✅ error shown |
| Comma in name | `Union St, Main Gate, 12` | name keeps its comma | ✅ correct |
| HTML in name | `<b>X</b>, 3` | shown as text, not run as HTML | ✅ correct |

<!-- Add screenshots of the app running these cases, e.g. screenshots/error.png -->

## Author & AI Acknowledgment

Author: 李昀泽 (NetID 25tn69), CISC 121 Section 002, Fall 2026.

AI use (Level 4, allowed for the project): I used Claude (Anthropic) as an AI assistant
throughout this project. I chose the problem (Shuttle Stop Crowd Ranking), selected the
algorithm (Merge Sort), and decided how the app should be deployed. Claude generated the
initial drafts of the code (`app.py`, `sorting.py`), the tests (`test_sorting.py`), and this
README. After that, I took full ownership of validating and running the project: I read
through all the generated code line by line to understand how the merge sort logic and the
app's data flow worked, and to check that the implementation matched the intended algorithm
and requirements. I ran the code locally myself, executed the test suite (`test_sorting.py`)
and confirmed that all tests passed, and additionally tested the app with my own inputs to
check the rankings against the expected results. With Claude's help, I deployed the app to
Render (as a free Web Service, following the course's Dec 2 deployment update), to GitHub, and
to Hugging Face (as a free Gradio-Lite Static Space); I created and logged in to these
accounts myself. When the deployment ran into errors (Gradio-Lite dependency versions, text
colours in dark mode), Claude diagnosed and fixed them, and I tested the live running app to
verify it produced the correct rankings end to end.

Other sources: CISC 121 lecture notes (W10L1 Merge Sort; RecursiveSorts reading),
Gradio and Gradio-Lite documentation, Render and Hugging Face Spaces documentation.
