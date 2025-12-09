import pytest
import abjad
import sys
import os

# Add parent directory to path so we can import the script
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Import your module (assuming it is named scales.py)
import scales


def test_c_major_pitches():
    """Test that C Major generates the correct sequence of notes."""
    pitches = scales.get_scale_pitches("c'", "major")
    note_names = [scales.get_safe_pitch_string(p) for p in pitches]

    # Expected: c d e f g a b c
    expected = ["c'", "d'", "e'", "f'", "g'", "a'", "b'", "c''"]
    assert note_names == expected


def test_c_phrygian_respelling():
    """
    Test the robust respelling logic.
    C Phrygian should be [C, Db, Eb, F, G, Ab, Bb, C]
    It should NOT use C# or D#.
    """
    pitches = scales.get_scale_pitches("c'", "phrygian")
    note_names = [scales.get_safe_pitch_string(p) for p in pitches]

    # Check specifically for flat spellings
    assert "df'" in note_names, "C Phrygian should contain Db (df), not C#"
    assert "ef'" in note_names, "C Phrygian should contain Eb (ef), not D#"
    assert "af'" in note_names
    assert "bf'" in note_names


def test_a_minor_harmonic():
    """Test Harmonic Minor (raised 7th)."""
    pitches = scales.get_scale_pitches("a", "minor_harmonic")
    note_names = [scales.get_safe_pitch_string(p) for p in pitches]

    # Expected: a b c d e f gs a
    expected = ["a", "b", "c'", "d'", "e'", "f'", "gs'", "a'"]
    assert note_names == expected


def test_chromatic_count():
    """Test that chromatic scale returns 13 notes (octave inclusive)."""
    pitches = scales.get_scale_pitches("c'", "chromatic")
    assert len(pitches) == 13


def test_lilypond_file_creation():
    """
    Smoke test: Ensure the Abjad LilyPondFile object is created without crashing.
    """
    data = [("c'", "major"), ("a", "minor_natural")]

    # Note: create_lilypond_file arguments: (data, paper_size, separate_pages, header_markup)
    lp_file = scales.create_lilypond_file(data, "a4", False, r"\markup { Test }")

    # Check that we got a LilyPond file object back
    assert isinstance(lp_file, abjad.LilyPondFile)

    # Check that the file contains our custom Score objects
    # (Abjad structure is complex, but we can check if items exist)
    assert len(lp_file.items) > 0


def test_invalid_scale_error():
    """Ensure invalid scale names raise a ValueError."""
    with pytest.raises(ValueError):
        scales.get_scale_pitches("c'", "super_mega_scale")


def test_invalid_root_error():
    """Ensure invalid root syntax raises a ValueError."""
    with pytest.raises(ValueError):
        scales.get_scale_pitches("H#", "major")