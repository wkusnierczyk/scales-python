import argparse
import sys
import os
import shutil
import abjad
from pathlib import Path

# --- 1. ROBUST SETUP ---
search_candidates = [
    Path("/opt/homebrew/bin"),
    Path("/usr/local/bin"),
    Path("/usr/bin"),
    Path(r"C:\Program Files (x86)\LilyPond\usr\bin"),
    Path(r"C:\Program Files\LilyPond\usr\bin"),
]

if not shutil.which("lilypond"):
    current_path_str = os.environ.get("PATH", "")
    existing_paths = list(filter(None, current_path_str.split(os.pathsep)))

    new_valid_paths = [
        str(p) for p in search_candidates
        if p.exists() and p.is_dir() and str(p) not in existing_paths
    ]

    if new_valid_paths:
        full_path_list = new_valid_paths + existing_paths
        os.environ["PATH"] = os.pathsep.join(full_path_list)

# --- 2. DATA ---
SCALE_PATTERNS = {
    "ionian": [2, 2, 1, 2, 2, 2, 1],
    "major": [2, 2, 1, 2, 2, 2, 1],
    "dorian": [2, 1, 2, 2, 2, 1, 2],
    "phrygian": [1, 2, 2, 2, 1, 2, 2],
    "lydian": [2, 2, 2, 1, 2, 2, 1],
    "mixolydian": [2, 2, 1, 2, 2, 1, 2],
    "aeolian": [2, 1, 2, 2, 1, 2, 2],
    "locrian": [1, 2, 2, 1, 2, 2, 2],
    "minor_natural": [2, 1, 2, 2, 1, 2, 2],
    "minor_harmonic": [2, 1, 2, 2, 1, 3, 1],
    "minor_melodic": [2, 1, 2, 2, 2, 2, 1],
    "chromatic": [1] * 12,
    "whole_tone": [2, 2, 2, 2, 2, 2],
    "pentatonic_major": [2, 2, 3, 2, 3],
    "pentatonic_minor": [3, 2, 2, 3, 2]
}


def get_scale_pitches(root, scale_type):
    scale_key = scale_type.lower().replace(" ", "_")
    if scale_key not in SCALE_PATTERNS:
        raise ValueError(f"Scale '{scale_type}' not found.")

    intervals = SCALE_PATTERNS[scale_key]
    try:
        current_pitch = abjad.NamedPitch(root)
    except Exception:
        raise ValueError(f"Invalid root note: '{root}'.")

    pitches = [current_pitch]
    for interval in intervals:
        new_pitch = current_pitch + interval
        pitches.append(new_pitch)
        current_pitch = new_pitch

    # Attempt to respell nicely (e.g. C# -> Db)
    pitches = respell_as_diatonic(pitches)
    return pitches


def get_safe_pitch_string(pitch_obj):
    try:
        return abjad.lilypond(pitch_obj)
    except Exception:
        s = str(pitch_obj)
        if "NamedPitch" in s:
            import re
            match = re.search(r"['\"](.*?)['\"]", s)
            if match: return match.group(1)
        return s


def respell_as_diatonic(pitches):
    """
    Forces sequential letter names (C, D, E...) if possible.
    Includes strict checks to avoid triple-sharps/flats.
    """
    if len(pitches) != 8:
        return pitches

    diatonic_order = ['c', 'd', 'e', 'f', 'g', 'a', 'b']
    diatonic_semitones = {'c': 0, 'd': 2, 'e': 4, 'f': 5, 'g': 7, 'a': 9, 'b': 11}

    try:
        root = pitches[0]
        root_str = get_safe_pitch_string(root).replace("'", "").replace(",", "")
        root_letter = root_str[0].lower()
        if root_letter not in diatonic_order: return pitches
        start_index = diatonic_order.index(root_letter)
    except:
        return pitches

    respelled = [root]

    for i in range(1, len(pitches)):
        target_idx = (start_index + i) % 7
        target_letter = diatonic_order[target_idx]

        actual_pitch = pitches[i]
        actual_val = float(abjad.NumberedPitch(actual_pitch))
        base_val = diatonic_semitones[target_letter]

        current_pc = actual_val % 12
        delta = int((current_pc - base_val + 6) % 12 - 6)

        # Fallback if the interval is too extreme for standard notation
        if abs(delta) > 2:
            respelled.append(actual_pitch)
            continue

        acc_map = {0: "", 1: "s", 2: "ss", -1: "f", -2: "ff"}
        acc_str = acc_map.get(delta, "")

        k = int(round((actual_val - base_val - delta) / 12.0))
        ticks = "'" * (k + 1) if k >= 0 else "," * (abs(k) - 1)
        final_str = f"{target_letter}{acc_str}{ticks}"

        try:
            respelled.append(abjad.NamedPitch(final_str))
        except:
            respelled.append(actual_pitch)

    return respelled


def format_title_string(root_str, suffix_text=""):
    """
    Formats the title with proper LilyPond typography.
    - \concat + \fontsize -2 for smaller, tighter accidentals.
    """
    clean = root_str.replace("'", "").replace(",", "")
    if not clean: return ""

    note_letter = clean[0].upper()
    accidental_markup = ""
    if "s" in clean:
        accidental_markup = r" \fontsize #-2 \sharp"
    elif "f" in clean:
        accidental_markup = r" \fontsize #-2 \flat"

    if accidental_markup:
        combined = f"\\concat {{ {note_letter} {accidental_markup} }}"
    else:
        combined = note_letter

    if suffix_text:
        return f"{{ {combined} \\hspace #0.4 {suffix_text} }}"
    else:
        return f"{{ {combined} }}"


def create_score(scales_data, paper_size, separate_pages, header_title_markup):
    score = abjad.Score()

    for idx, (root, s_type) in enumerate(scales_data):
        pitches = get_scale_pitches(root, s_type)

        notes = []
        for p in pitches:
            p_str = get_safe_pitch_string(p)

            # --- FINAL SAFETY NET ---
            # If the pitch string contains triple accidentals ('fff' or 'sss'),
            # we MUST simplify it (e.g. Gbbb -> E) or LilyPond crashes.
            if "fff" in p_str or "sss" in p_str:
                p_simple = abjad.NamedPitch(abjad.NumberedPitch(p))
                p_str = get_safe_pitch_string(p_simple)

            notes.append(abjad.Note(p_str + "4"))

        staff = abjad.Staff(notes)

        pretty_scale = s_type.replace('_', ' ').title()
        formatted_label = format_title_string(root, pretty_scale)

        markup = abjad.Markup(f"\\markup \\bold {formatted_label}")
        abjad.attach(markup, staff[0], direction=abjad.UP)
        score.append(staff)

        if separate_pages and idx < len(scales_data) - 1:
            abjad.attach(abjad.LilyPondLiteral(r"\pageBreak", "after"), staff[-1])

    # Paper Block
    dims = {'a4': (210, 297), 'letter': (215.9, 279.4)}
    w, h = dims.get(paper_size.lower(), dims['a4'])

    paper_block = abjad.Block(name="paper")
    paper_block.items.append(f'paper-width = {w}\\mm')
    paper_block.items.append(f'paper-height = {h}\\mm')
    paper_block.items.append(r'top-margin = 20\mm')
    paper_block.items.append(r'bottom-margin = 20\mm')
    paper_block.items.append(r'left-margin = 20\mm')
    paper_block.items.append(r'right-margin = 20\mm')

    # Header Block
    header_block = abjad.Block(name="header")
    header_block.items.append(f'title = {header_title_markup}')
    header_block.items.append(r'tagline = "Generated by Musical Scale Tool"')

    lp_file = abjad.LilyPondFile(items=[header_block, paper_block, score])
    return lp_file


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=str, default="c'")
    parser.add_argument("--scale", type=str, default="major")
    parser.add_argument("--paper", type=str, default="a4")
    parser.add_argument("--paged", action="store_true")
    parser.add_argument("--midi", action="store_true")
    parser.add_argument("--output", type=str, default="scales")
    args = parser.parse_args()

    if not shutil.which("lilypond"):
        print("CRITICAL ERROR: 'lilypond' executable not found.")
        sys.exit(1)

    work_list = []
    if args.scale.lower() == "all":
        for s in SCALE_PATTERNS.keys(): work_list.append((args.root, s))
        scale_display_name = "All Scales"
    else:
        work_list.append((args.root, args.scale))
        scale_display_name = args.scale.replace('_', ' ').title()

    formatted_header = format_title_string(args.root, scale_display_name)
    title_markup = f'\\markup {{ {formatted_header} }}'

    print(f"Engraving {len(work_list)} scales...")

    lp_file = create_score(work_list, args.paper, args.paged, title_markup)

    ly_path = f"{args.output}.ly"
    abjad.persist.as_ly(lp_file, ly_file_path=ly_path)

    pdf_path = f"{args.output}.pdf"
    try:
        abjad.persist.as_pdf(lp_file, pdf_file_path=pdf_path)
    except Exception as e:
        print(f"Abjad warning: {e}")

    if os.path.exists(pdf_path):
        print(f"SUCCESS! PDF Saved: {os.path.abspath(pdf_path)}")
    else:
        print(f"\nFAILURE: PDF not created.")
        log_path = f"{args.output}.log"
        if os.path.exists(log_path):
            with open(log_path, 'r') as f: print(f.read())

    if args.midi:
        try:
            abjad.persist.as_midi(lp_file, midi_file_path=f"{args.output}.midi")
            print("MIDI Saved.")
        except Exception:
            pass


if __name__ == "__main__":
    main()
