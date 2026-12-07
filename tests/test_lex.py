"""Tests for the lexers."""
import ly.document
import ly.lex._token
import ly.lex.html
import ly.lex.lilypond
import ly.rhythm


DIGIT_TOKENS = (ly.lex._token.Numeric,
                ly.lex.lilypond.Fingering,
                ly.lex.lilypond.StringNumber,
                ly.lex.lilypond.ChordStepNumber,
                ly.lex.lilypond.FigureStep,
                ly.lex.lilypond.TempoSeparator,
                ly.lex.lilypond.Scaling)

TO_FULLWIDTH = str.maketrans('0123456789', '０１２３４５６７８９')

SOURCES = [
    '#(display 42)',
    '#(x 1/2)',
    '#(x 1.5)',
    '\\tempo 4 = 60 - 80',
    '\\time 3/4',
    'c4',
    'c-4',
    '\\override NoteHead.font-size = 2',
    '\\chords { c1:5 }',
    '\\figures { <1> }',
    '\\score { { c1*2 } }',
    '\\score { \\new TabStaff { c4\\4 } }',
]


def digit_tokens(text, mode=None):
    """Return the text of every token the lexer only reads as such because of
    the digits in it."""
    doc = ly.document.Document(text, mode)
    return [str(t) for block in doc
            for t in doc.tokens(block) if isinstance(t, DIGIT_TOKENS)]


def test_ascii_digits_are_read():
    for source in SOURCES:
        assert digit_tokens(source), source


def test_fullwidth_digits_are_not_read():
    for source in SOURCES:
        fullwidth = source.translate(TO_FULLWIDTH)
        assert digit_tokens(fullwidth) == [], fullwidth


def entity_refs(text):
    doc = ly.document.Document(text, 'html')
    return [str(t) for block in doc
            for t in doc.tokens(block) if isinstance(t, ly.lex.html.EntityRef)]


def test_only_ascii_digits_form_a_numeric_entity():
    assert entity_refs('&#65;') == ['&#65;']
    assert entity_refs('&#65;'.translate(TO_FULLWIDTH)) == []


def lilypond_tokens(text):
    doc = ly.document.Document(text)
    return [(type(t).__name__, str(t)) for block in doc
            for t in doc.tokens(block) if not isinstance(t, ly.lex.Space)]


def test_spanner_id_is_one_token():
    tokens = lilypond_tokens(r"\fixed c' { c\=1( d\=2( e\=1) f\=2) }")

    assert [t for t in tokens if t[0] == 'SpannerId'] == [
        ('SpannerId', r'\=1'), ('SpannerId', r'\=2'),
        ('SpannerId', r'\=1'), ('SpannerId', r'\=2')]
    assert not [t for t in tokens if t[0] in ('Length', 'OctaveCheck')]


def test_spanner_id_in_a_chord():
    tokens = lilypond_tokens(r"\fixed c' { <c\=A( e\=2^(>4 <d\=A) f\=2)> }")

    assert [t[1] for t in tokens if t[0] == 'SpannerId'] == [
        r'\=A', r'\=2', r'\=A', r'\=2']
    assert not [t for t in tokens if t[0] in ('ErrorInChord', 'Unparsed')
                and t[1] != "'"]


def test_rhythm_leaves_spanner_ids_alone():
    source = r"\fixed c' { c4\=1( d\=2( e\=1) f\=2) }"
    doc = ly.document.Document(source)

    ly.rhythm.rhythm_double(ly.document.Cursor(doc))

    assert doc.plaintext() == r"\fixed c' { c2\=1( d\=2( e\=1) f\=2) }"
