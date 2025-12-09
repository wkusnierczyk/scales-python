# Musical Scale Generator

A robust Python CLI tool that generates musical scales in standard notation (PDF) and audio (MIDI) using [Abjad](https://abjad.github.io/) and [LilyPond](https://lilypond.org/).

This tool automatically handles music theory details (like diatonic respelling), safety checks for impossible notes (triple-sharps/flats), and professional typesetting (spacing and headers).

## Prerequisites

**CRITICAL**: You must install LilyPond on your system first. It is **not** a Python package and cannot be installed via pip.

### macOS
```bash
brew install lilypond
```

### Linux (Debian/Ubuntu)
```bash
sudo apt-get update
sudo apt-get install lilypond
```

### Windows
1. Download the installer from [lilypond.org](https://lilypond.org/download.html).
2. Run the installer.
3. **Important**: Add the LilyPond `bin` folder to your System PATH environment variable so Python can see it.

---

## Installation

1. Clone this repository:
   ```bash
   git clone <your-repo-url>
   cd musical-scale-generator
   ```

2. **Install Python Dependencies** (Abjad):
   Since this project uses a `pyproject.toml` file, you can install all required libraries with one command. We recommend installing in "editable" mode (`-e`) so you can modify the script if needed.

   ```bash
   pip install -e .
   ```
   
   *This command reads `pyproject.toml` and installs `abjad` automatically.*

---

## Usage

Once installed, you can use the command `scale-gen` (or run `python scales.py`) in your terminal.

### Basic Example
Generate a C Major scale (PDF only):
```bash
scale-gen --root "c'" --scale "major"
```

### Generate Audio (MIDI)
Generate a D Harmonic Minor scale with a MIDI file for playback:
```bash
scale-gen --root "d'" --scale "minor_harmonic" --midi --output "d_harmonic"
```
*Outputs: `d_harmonic.pdf` and `d_harmonic.midi`*

### Workbook Mode
Generate **all** available scales for a specific root note. This automatically formats the document with page breaks or vertical spacing.
```bash
scale-gen --root "g'" --scale "all" --paged --output "g_scale_workbook"
```

---

## Command Reference

```text
usage: scales.py [-h] [--root ROOT] [--scale SCALE] [--paper {a4,letter}] 
                 [--paged] [--midi] [--output OUTPUT]

options:
  -h, --help           show this help message and exit
  --root ROOT          Root note in LilyPond format (default: c')
  --scale SCALE        Scale type or 'all' (default: major)
  --paper {a4,letter}  Paper size (default: a4)
  --paged              If set, puts each scale on a new page.
  --midi               Generate a MIDI audio file alongside the PDF.
  --output OUTPUT      Output filename without extension (default: scales).
```

---

## Note Syntax (LilyPond)

When specifying the `--root`, use standard LilyPond absolute pitch notation:

| Pitch | Notation Example | Description |
| :--- | :--- | :--- |
| **Middle C** | `c'` | The standard starting point |
| **Octave Up** | `c''` | High C |
| **Octave Down** | `c` | Low C |
| **Sharps** | `fs'` | F-sharp (think "F sharp") |
| **Flats** | `bf'` | B-flat (think "B flat") |

---

## Supported Scales

You can use any of the following names with the `--scale` argument:

* **Standard**: `major`, `minor_natural`, `minor_harmonic`, `minor_melodic`
* **Modes**: `ionian`, `dorian`, `phrygian`, `lydian`, `mixolydian`, `aeolian`, `locrian`
* **Other**: `chromatic`, `whole_tone`, `pentatonic_major`, `pentatonic_minor`

## Troubleshooting

**"lilypond executable not found"**
* Run `which lilypond` (Mac/Linux) or `where lilypond` (Windows) in your terminal to ensure it is installed.
* If it is installed but Python cannot find it, ensure the folder containing the `lilypond` executable is in your system's `PATH`.

## License
MIT
