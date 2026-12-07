"""Tests for reading music items from LilyPond source."""
from fractions import Fraction

import ly.document
import ly.music
from ly.music.items import (Command, MusicList, Note, Number, Repeat, Scheme,
                            SchemeItem, Tempo, TimeSignature, Unpitched)


def read(text):
    """Return the items in the outer { } of text."""
    return list(ly.music.document(ly.document.Document(text))[0])


def number_values(item):
    return [i.value() if isinstance(i, Number)
            else int(next(i.find(SchemeItem)).token) for i in item]


def test_repeat_after_tempo_is_kept():
    for tempo in ('\\tempo 4 = 60', '\\tempo 4 = 60-80',
                  '\\tempo "Allegro"', '\\tempo "Allegro" 4. = 72'):
        tempo_item, repeat = read(
            '{ %s \\repeat volta 2 { c\'1 } c\'1 }' % tempo)[:2]
        assert isinstance(tempo_item, Tempo), tempo
        assert isinstance(repeat, Repeat), tempo
        assert repeat.specifier() == 'volta'
        assert isinstance(repeat[-1], MusicList)


def test_tempo_before_a_note_is_unchanged():
    tempo, note = read('{ \\tempo 4 = 60 c\'1 }')
    assert isinstance(tempo, Tempo)
    assert tempo.fraction() == Fraction(1, 4)
    assert tempo.tempo() == [60]
    assert isinstance(note, Note)


def test_ottava_number_is_not_a_duration():
    items = read('{ \\ottava 1 c\'\'1 \\ottava -1 c1 \\ottava #-2 c,1 \\ottava 0 }')
    assert not [i for i in items if isinstance(i, Unpitched)]
    ottavas = [i for i in items if isinstance(i, Command)]
    assert [number_values(o) for o in ottavas] == [[1], [-1], [-2], [0]]
    assert len([i for i in items if isinstance(i, Note)]) == 3


def test_bar_number_check_number_is_not_a_duration():
    items = read('{ \\barNumberCheck 1 c\'1 \\barNumberCheck 12 c\'1 '
                 '\\barNumberCheck #3 c\'1 }')
    assert [type(i) for i in items] == [Command, Note] * 3
    assert [number_values(i) for i in items[::2]] == [[1], [12], [3]]


def test_shift_durations_reads_two_numbers_then_leaves_the_music():
    items = read('{ \\shiftDurations 1 0 { c\'2 } \\shiftDurations -1 1 c\'4 '
                 '\\shiftDurations #1 #0 c\'4 }')
    assert [type(i) for i in items] == [Command, MusicList, Command, Note,
                                        Command, Note]
    assert [number_values(i) for i in items[::2]] == [[1, 0], [-1, 1], [1, 0]]


def test_time_with_beat_structure():
    for text, beats, num, fraction in (
            ('\\time 2,2 4/4', (2, 2), 4, Fraction(1, 4)),
            ('\\time 3,2,2 7/8', (3, 2, 2), 7, Fraction(1, 8)),
            ('\\time 3/4', None, 3, Fraction(1, 4))):
        items = read('{ %s c\'1 }' % text)
        assert [type(i) for i in items] == [TimeSignature, Note], text
        time = items[0]
        assert time.beatstructure() == beats, text
        assert (time.numerator(), time.fraction()) == (num, fraction), text


def test_time_with_scheme_beat_structure_is_unchanged():
    time, note = read('{ \\time #\'(2 2) 4/4 c\'1 }')
    assert isinstance(time.beatstructure(), Scheme)
    assert time.measure_length() == 1
    assert isinstance(note, Note)
