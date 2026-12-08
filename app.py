"""
Shuttle Stop Crowd Ranking - CISC 121 Project
Gradio app that ranks campus shuttle stops by crowd size with Merge Sort
and lets the user step through every split, comparison and merge.

Run locally:   pip install -r requirements.txt  then  python app.py
Online: deployed on Render (python app.py); a Gradio-Lite copy also runs on Hugging Face.
"""

import os

import gradio as gr

from sorting import (MAX_STOPS, generate_random, merge_sort_steps,
                     parse_input, render_frame_html, stops_to_text)

EXAMPLE_INPUT = """Stauffer Library, 42
Goodwin Hall, 17
ARC, 55
JDUC, 8
Leonard Hall, 30
West Campus, 23
BioSciences, 30
Victoria Hall, 12"""

INTRO = f"""
# 🚌 Shuttle Stop Crowd Ranking — Merge Sort
**Problem:** there is one extra shuttle. Which stop should it go to first?
This app ranks the stops from **most to least crowded** using **Merge Sort**
(written by hand — no `sorted()` or `.sort()`), and shows every step.

**How to use:**
1. Type one stop per line as `Stop name, crowd count` (up to {MAX_STOPS} stops),
   or press **Generate random stops**.
2. Press **Sort with Merge Sort**.
3. Use **◀ Previous / Next ▶** or the slider to watch the algorithm.

**Colours:** 🟦 left half · 🟧 right half · 🟥 the two stops being compared ·
🟩 already merged in order · ⬜ not part of this step
"""


def run_sort(text):
    """Button handler: validate input, run Merge Sort, show step 1."""
    try:
        stops = parse_input(text)
    except ValueError as err:
        return ([], gr.update(minimum=1, maximum=1, value=1),
                "", [], f"⚠️ **Input problem:** {err}")

    result, frames, comparisons = merge_sort_steps(stops)

    table = []
    for rank in range(len(result)):
        stop = result[rank]
        table.append([rank + 1, stop.name, stop.crowd])

    top = result[0]
    ties = []
    for stop in result[1:]:
        if stop.crowd == top.crowd:
            ties.append(stop.name)
    summary = (f"✅ Send the extra shuttle to **{top.name}** "
               f"({top.crowd} people waiting).")
    if ties:
        summary += (f" Note: {', '.join(ties)} also has {top.crowd} people — "
                    f"{top.name} is listed first because it was entered first "
                    "(Merge Sort is stable).")
    summary += (f"\n\nSorted {len(result)} stop(s) in {len(frames)} steps "
                f"using {comparisons} comparison(s).")

    first_view = render_frame_html(frames[0], 1, len(frames))
    return (frames, gr.update(minimum=1, maximum=len(frames), value=1),
            first_view, table, summary)


def show_step(step, frames):
    """Draw the chosen step."""
    if not frames:
        return ""
    step = int(max(1, min(step, len(frames))))
    return render_frame_html(frames[step - 1], step, len(frames))


def move(step, frames, delta):
    """Go one step back (delta=-1) or forward (delta=+1)."""
    if not frames:
        return 1, ""
    new_step = int(max(1, min(step + delta, len(frames))))
    return new_step, show_step(new_step, frames)


def make_random(n):
    """Fill the input box with random stops."""
    return stops_to_text(generate_random(n))


with gr.Blocks(title="Shuttle Stop Crowd Ranking") as demo:
    frames_state = gr.State([])

    gr.Markdown(INTRO)

    with gr.Row():
        with gr.Column(scale=1):
            stops_box = gr.Textbox(label="Shuttle stops (Stop name, crowd count)",
                                   value=EXAMPLE_INPUT, lines=10)
            with gr.Row():
                how_many = gr.Slider(2, MAX_STOPS, value=8, step=1,
                                     label="Number of random stops")
                random_btn = gr.Button("🎲 Generate random stops")
            sort_btn = gr.Button("Sort with Merge Sort", variant="primary")
            summary_md = gr.Markdown()
            ranking = gr.Dataframe(headers=["Rank", "Stop", "Crowd count"],
                                   label="Final ranking (most crowded first)",
                                   interactive=False)

        with gr.Column(scale=1):
            with gr.Row():
                prev_btn = gr.Button("◀ Previous")
                next_btn = gr.Button("Next ▶")
            step_slider = gr.Slider(1, 1, value=1, step=1, label="Step")
            step_view = gr.HTML()

    random_btn.click(make_random, inputs=how_many, outputs=stops_box)
    sort_btn.click(run_sort, inputs=stops_box,
                   outputs=[frames_state, step_slider, step_view, ranking,
                            summary_md])
    step_slider.change(show_step, inputs=[step_slider, frames_state],
                       outputs=step_view)
    prev_btn.click(lambda s, f: move(s, f, -1),
                   inputs=[step_slider, frames_state],
                   outputs=[step_slider, step_view])
    next_btn.click(lambda s, f: move(s, f, +1),
                   inputs=[step_slider, frames_state],
                   outputs=[step_slider, step_view])

# Launch here (not under __main__) so Gradio-Lite on Hugging Face also runs it.
# Render gives the port in the PORT environment variable; locally it is 7860.
demo.launch(server_name="0.0.0.0",
            server_port=int(os.environ.get("PORT", 7860)))
