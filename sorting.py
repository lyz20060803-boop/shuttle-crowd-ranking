"""
Core logic for the Shuttle Stop Crowd Ranking app (CISC 121 project).

This module has no Gradio code, so it can be tested on its own.

Contents
--------
- Stop                : one shuttle stop (name, crowd count, original position)
- parse_input()       : turns the user's text into a list of Stops (with checks)
- generate_random()   : makes a random list of stops for the demo button
- merge_sort_steps()  : my own Merge Sort (no sorted() / list.sort()),
                        which also records every step as a "frame"
- render_frame_html() : draws one frame as coloured bars for the GUI

The list is sorted in DESCENDING order of crowd_count, so the most crowded
stop ends up first (that is where the extra shuttle should go).
Merge Sort is stable: stops with the same crowd count keep the order the
user typed them in.
"""

import html
import random
from dataclasses import dataclass

MAX_STOPS = 20          # keeps the animation short enough to follow
MAX_CROWD = 10000       # an upper limit that is unrealistic for one stop

STOP_NAMES = [
    "Stauffer Library", "Mackintosh-Corry", "Goodwin Hall", "Stirling Hall",
    "BioSciences", "Leonard Hall", "Victoria Hall", "West Campus",
    "Queen's Centre", "Kingston Hall", "Summerhill", "Duncan McArthur",
    "Botterell Hall", "Jeffery Hall", "Chown Hall", "Union Gallery",
    "ARC", "Isabel Bader Centre", "JDUC", "Gordon Hall",
]


@dataclass
class Stop:
    """One shuttle stop."""
    name: str
    crowd: int
    order: int  # position in the user's input (used to show stability)


# ---------------------------------------------------------------------------
# Input handling
# ---------------------------------------------------------------------------

def parse_input(text):
    """
    Convert text like
        Stauffer Library, 42
        Goodwin Hall, 17
    into a list of Stop objects.

    Raises ValueError with a message the user can understand if the input
    is not valid.
    """
    if text is None or text.strip() == "":
        raise ValueError("Please enter at least one stop, one per line, "
                         "like:  Stauffer Library, 42")

    stops = []
    line_number = 0
    for raw_line in text.splitlines():
        line_number += 1
        line = raw_line.strip()
        if line == "":
            continue  # ignore blank lines

        parts = line.rsplit(",", 1)  # split on the LAST comma only
        if len(parts) != 2:
            raise ValueError(f"Line {line_number} ('{line}') is missing a comma. "
                             "Use the format:  Stop name, crowd count")

        name = parts[0].strip()
        count_text = parts[1].strip()

        if name == "":
            raise ValueError(f"Line {line_number}: the stop name is empty.")
        try:
            crowd = int(count_text)
        except ValueError:
            raise ValueError(f"Line {line_number}: '{count_text}' is not a whole "
                             "number. Crowd count must be an integer like 25.")
        if crowd < 0:
            raise ValueError(f"Line {line_number}: crowd count cannot be negative.")
        if crowd > MAX_CROWD:
            raise ValueError(f"Line {line_number}: {crowd} people is too many "
                             f"(the limit is {MAX_CROWD}).")

        stops.append(Stop(name, crowd, len(stops)))

    if len(stops) == 0:
        raise ValueError("Please enter at least one stop.")
    if len(stops) > MAX_STOPS:
        raise ValueError(f"Please enter at most {MAX_STOPS} stops so the "
                         f"animation stays readable (you entered {len(stops)}).")
    return stops


def stops_to_text(stops):
    """Turn a list of Stops back into the text format used in the input box."""
    return "\n".join(f"{s.name}, {s.crowd}" for s in stops)


def generate_random(n=8, seed=None):
    """Return n random stops (different names, crowd counts 0-60)."""
    n = max(1, min(int(n), MAX_STOPS))
    rng = random.Random(seed)
    names = rng.sample(STOP_NAMES, n)
    return [Stop(names[i], rng.randint(0, 60), i) for i in range(n)]


# ---------------------------------------------------------------------------
# Merge Sort with step recording
# ---------------------------------------------------------------------------

def merge_sort_steps(stops):
    """
    Sort the stops by crowd count (largest first) using Merge Sort.

    Returns (sorted_stops, frames, comparisons) where each frame is a dict:
        "array":   the list of Stops as it should be drawn at this step
        "roles":   {index: role} telling the drawing which bars to colour
                   (roles: "left", "right", "compare", "placed", "done")
        "message": a sentence explaining the step
    """
    arr = list(stops)              # work on a copy; never change the input
    frames = []
    stats = {"comparisons": 0}

    def snapshot(display, roles, message):
        """Save one frame of the animation."""
        frames.append({"array": list(display), "roles": dict(roles),
                       "message": message})

    def label(lo, hi):
        # human-friendly positions (1-based, inclusive)
        return f"positions {lo + 1}-{hi}"

    def sort(lo, hi, depth):
        """Sort arr[lo:hi] in place."""
        # Base case: 0 or 1 stop is already sorted.
        if hi - lo <= 1:
            return

        # 1. DIVIDE: split the range into two halves.
        mid = (lo + hi) // 2
        roles = {}
        for k in range(lo, mid):
            roles[k] = "left"
        for k in range(mid, hi):
            roles[k] = "right"
        snapshot(arr, roles,
                 f"Split {label(lo, hi)} into a left half ({label(lo, mid)}) "
                 f"and a right half ({label(mid, hi)}).")

        # 2. CONQUER: sort each half recursively.
        sort(lo, mid, depth + 1)
        sort(mid, hi, depth + 1)

        # 3. COMBINE: merge the two sorted halves.
        merge(lo, mid, hi)

    def merge(lo, mid, hi):
        """Merge the sorted halves arr[lo:mid] and arr[mid:hi]."""
        left = arr[lo:mid]
        right = arr[mid:hi]
        merged = []
        i = 0   # next unused stop in left
        j = 0   # next unused stop in right

        def show(message, compare=True):
            # Draw the range as: merged so far | rest of left | rest of right.
            # This is always a valid ordering of the same stops, so the bars
            # never "duplicate" while merging.
            display = arr[:lo] + merged + left[i:] + right[j:] + arr[hi:]
            roles = {}
            k = lo
            for _ in merged:
                roles[k] = "placed"
                k += 1
            for idx in range(i, len(left)):
                roles[k] = "compare" if (compare and idx == i) else "left"
                k += 1
            for idx in range(j, len(right)):
                roles[k] = "compare" if (compare and idx == j) else "right"
                k += 1
            snapshot(display, roles, message)

        while i < len(left) and j < len(right):
            a, b = left[i], right[j]
            stats["comparisons"] += 1
            # ">=" keeps the left stop first when counts are equal -> stable.
            if a.crowd >= b.crowd:
                show(f"Compare {a.name} ({a.crowd}) with {b.name} ({b.crowd}): "
                     f"{a.crowd} >= {b.crowd}, so {a.name} goes next.")
                merged.append(a)
                i += 1
            else:
                show(f"Compare {a.name} ({a.crowd}) with {b.name} ({b.crowd}): "
                     f"{b.crowd} > {a.crowd}, so {b.name} goes next.")
                merged.append(b)
                j += 1

        # One half is used up; copy whatever is left of the other half.
        while i < len(left):
            merged.append(left[i])
            i += 1
        while j < len(right):
            merged.append(right[j])
            j += 1

        # Write the merged result back into the working list.
        for k in range(len(merged)):
            arr[lo + k] = merged[k]

        roles = {}
        for k in range(lo, hi):
            roles[k] = "placed"
        snapshot(arr, roles, f"Merged {label(lo, hi)}: this part is now "
                             "sorted from most to least crowded.")

    snapshot(arr, {}, f"Start: {len(arr)} stop(s) in the order you entered them.")
    sort(0, len(arr), 0)
    done_roles = {}
    for k in range(len(arr)):
        done_roles[k] = "done"
    snapshot(arr, done_roles,
             f"Done! Sorted with {stats['comparisons']} comparison(s). "
             "The top stop is the most crowded.")
    return arr, frames, stats["comparisons"]


# ---------------------------------------------------------------------------
# Drawing
# ---------------------------------------------------------------------------

ROLE_COLOURS = {
    "left": "#60a5fa",     # blue   - left half
    "right": "#f59e0b",    # orange - right half
    "compare": "#ef4444",  # red    - the two stops being compared
    "placed": "#22c55e",   # green  - already merged into place
    "done": "#16a34a",     # dark green - final result
    None: "#9ca3af",       # grey   - not involved in this step
}


def render_frame_html(frame, step_number, total_steps):
    """Return an HTML string that draws one frame as horizontal bars."""
    stops = frame["array"]
    biggest = 1
    for s in stops:
        if s.crowd > biggest:
            biggest = s.crowd

    rows = []
    for idx in range(len(stops)):
        s = stops[idx]
        colour = ROLE_COLOURS.get(frame["roles"].get(idx), ROLE_COLOURS[None])
        width = max(2, round(100 * s.crowd / biggest))
        rows.append(
            '<div style="display:flex;align-items:center;gap:8px;margin:3px 0;">'
            f'<div style="width:26px;text-align:right;color:#6b7280 !important;">{idx + 1}</div>'
            f'<div style="width:150px;overflow:hidden;white-space:nowrap;color:#111827 !important;'
            f'text-overflow:ellipsis;">{html.escape(s.name)}</div>'
            '<div style="flex:1;background:#f3f4f6;border-radius:4px;">'
            f'<div style="width:{width}%;background:{colour};color:white;'
            'border-radius:4px;padding:2px 6px;font-weight:600;color:white !important;'
            'box-sizing:border-box;'
            f'white-space:nowrap;">{s.crowd}</div></div></div>'
        )

    legend = " ".join(
        f'<span style="display:inline-block;margin-right:12px;color:#111827 !important;">'
        f'<span style="display:inline-block;width:12px;height:12px;'
        f'background:{ROLE_COLOURS[key]};border-radius:2px;"></span> {text}</span>'
        for key, text in [("left", "left half"), ("right", "right half"),
                          ("compare", "being compared"), ("placed", "merged")]
    )

    return (
        '<div style="font-family:sans-serif;font-size:14px;color:#111827;'
        'background:white;padding:12px;border-radius:8px;">'
        f'<div style="font-weight:700;margin-bottom:4px;color:#111827 !important;">Step {step_number} '
        f'of {total_steps}</div>'
        f'<div style="margin-bottom:10px;color:#111827 !important;">{html.escape(frame["message"])}</div>'
        + "".join(rows) +
        f'<div style="margin-top:10px;font-size:12px;color:#111827 !important;">{legend}</div></div>'
    )
