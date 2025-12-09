import unittest
import sys
import os
import abjad

# Add parent directory to path so we can import the 'scales' module
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import scales


class TestScales(unittest.TestCase):

    def test_c_major_pitches(self):
        """Test that C Major generates the correct sequence of notes."""
        pitches = scales.get_scale_pitches("c'", "major")
        note_names = [scales.get_safe_pitch_string(p) for p in pitches]

        # Expected: c d e f g a b c
        expected = ["c'", "d'", "e'", "f'", "g'", "a'", "b'", "c''"]
        self.assertEqual(note_names, expected)

    def test_c_phrygian_respelling(self):
        """
        Test the robust respelling logic.
        C Phrygian should be [C, Db, Eb, F, G, Ab, Bb, C]
        It should NOT use C# or D#.
        """
        pitches = scales.get_scale_pitches("c'", "phrygian")
        note_names = [scales.get_safe_pitch_string(p) for p in pitches]

        # Check specifically for flat spellings
        self.assertIn("df'", note_names, "C Phrygian should contain Db (df), not C#")
        self.assertIn("ef'", note_names, "C Phrygian should contain Eb (ef), not D#")
        self.assertIn("af'", note_names)
        self.assertIn("bf'", note_names)

    def test_a_minor_harmonic(self):
        """Test Harmonic Minor (raised 7th)."""
        pitches = scales.get_scale_pitches("a", "minor_harmonic")
        note_names = [scales.get_safe_pitch_string(p) for p in pitches]

        # Expected: a b c d e f gs a
        expected = ["a", "b", "c'", "d'", "e'", "f'", "gs'", "a'"]
        self.assertEqual(note_names, expected)

    def test_chromatic_count(self):
        """Test that chromatic scale returns 13 notes (octave inclusive)."""
        pitches = scales.get_scale_pitches("c'", "chromatic")
        self.assertEqual(len(pitches), 13)

    def test_lilypond_file_creation(self):
        """
        Smoke test: Ensure the Abjad LilyPondFile object is created without crashing.
        """
        data = [("c'", "major"), ("a", "minor_natural")]

        # Note: create_lilypond_file arguments: (data, paper_size, separate_pages, header_markup)
        lp_file = scales.create_lilypond_file(data, "a4", False, r"\markup { Test }")

        # Check that we got a LilyPond file object back
        self.assertIsInstance(lp_file, abjad.LilyPondFile)

        # Check that the file contains items (header, paper, layout, score...)
        self.assertTrue(len(lp_file.items) > 0)

    def test_invalid_scale_error(self):
        """Ensure invalid scale names raise a ValueError."""
        with self.assertRaises(ValueError):
            scales.get_scale_pitches("c'", "super_mega_scale")

    def test_invalid_root_error(self):
        """Ensure invalid root syntax raises a ValueError."""
        with self.assertRaises(ValueError):
            scales.get_scale_pitches("H#", "major")


if __name__ == '__main__':
    unittest.main()