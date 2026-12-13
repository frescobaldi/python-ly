"""Tests for ly.reformat."""
import ly.document
import ly.indent
import ly.reformat


def reformat(text, start=0, end=None):
    """Return the text reformatted, with the cursor from start to end."""
    doc = ly.document.Document(text)
    cursor = ly.document.Cursor(doc, start, end)
    ly.reformat.reformat(cursor, ly.indent.Indenter())
    return doc.plaintext()


def test_final_newline_is_added():
    assert reformat('{ c d }') == '{ c d }\n'
    assert reformat('{ c d }  ') == '{ c d }\n'
    assert reformat('{ c d } % end') == '{ c d } % end\n'


def test_final_newline_is_kept():
    assert reformat('{ c d }\n') == '{ c d }\n'


def test_blank_lines_at_the_end_are_removed():
    assert reformat('{ c d }\n\n\n') == '{ c d }\n'
    assert reformat('{ c d }\n  \n\t\n  ') == '{ c d }\n'


def test_blank_document_becomes_empty():
    assert reformat('') == ''
    assert reformat('\n') == ''
    assert reformat('  \n\n  ') == ''


def test_end_of_document_outside_the_cursor_is_kept():
    assert reformat('{ c d }\n{ e f }', 0, 7) == '{ c d }\n{ e f }'
    assert reformat('{ c d }\n\n\n', 9) == '{ c d }\n\n\n'


def test_end_of_document_inside_the_cursor_is_changed():
    assert reformat('{ c d }\n{ e f }', 8) == '{ c d }\n{ e f }\n'
    assert reformat('{ c d }\n{ e f }', 8, 15) == '{ c d }\n{ e f }\n'


def test_same_music_gives_the_same_output():
    sources = ['{ c d }', '{ c d }\n', '{ c d }\n\n', '{ c d }  \n  ']
    assert len({reformat(source) for source in sources}) == 1


def test_reformat_is_idempotent():
    for source in ['', '{ c d }', '{ c d }\n\n', '\\score {\n{ c }\n}']:
        once = reformat(source)
        assert reformat(once) == once, source
