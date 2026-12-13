"""Tests for the ly command."""
import os
import sys

import ly.cli.main

# Line ending that ly does not write on this platform
OTHER_LINESEP = '\n' if os.linesep == '\r\n' else '\r\n'


def run_ly(monkeypatch, *args):
    monkeypatch.setattr(sys, 'argv', ['ly', *args])
    return ly.cli.main.main()


def test_in_place_keeps_unchanged_file(tmp_path, monkeypatch):
    """Edits that cancel each other out leave the file alone."""
    # reformat indents the %%% comment and then moves it back to column 0
    text = '{\n  c1\n%%% comment\n}\n'
    path = tmp_path / 'test.ly'
    path.write_text(text, encoding='utf-8')
    os.utime(path, ns=(0, 0))
    assert run_ly(monkeypatch, '-i', 'reformat', str(path)) == 0
    assert path.read_text(encoding='utf-8') == text
    assert path.stat().st_mtime_ns == 0
    assert not (tmp_path / 'test.ly~').exists()


def test_in_place_writes_changed_file(tmp_path, monkeypatch):
    """A file whose text changes is written, with a backup."""
    text = '{\nc1\n}\n'
    path = tmp_path / 'test.ly'
    path.write_text(text, encoding='utf-8')
    assert run_ly(monkeypatch, '-i', 'reformat', str(path)) == 0
    assert path.read_text(encoding='utf-8') == '{\n  c1\n}\n'
    assert (tmp_path / 'test.ly~').read_text(encoding='utf-8') == text


def test_in_place_writes_file_with_other_line_endings(tmp_path, monkeypatch):
    """A file whose only change is its line endings is written."""
    text = '{\n  c1\n}\n'
    path = tmp_path / 'test.ly'
    path.write_bytes(text.replace('\n', OTHER_LINESEP).encode('utf-8'))
    assert run_ly(monkeypatch, '-i', 'reformat', str(path)) == 0
    assert path.read_bytes() == text.replace('\n', os.linesep).encode('utf-8')


def test_in_place_gives_the_output(tmp_path, monkeypatch):
    """Writing in place gives the same bytes as writing to another file."""
    path = tmp_path / 'test.ly'
    output = tmp_path / 'output.ly'
    for text in ('{\n  c1\n}\n', '{\n  c1\n%%% comment\n}\n', '{\nc1\n}\n'):
        for linesep in ('\n', '\r\n'):
            source = text.replace('\n', linesep).encode('utf-8')
            path.write_bytes(source)
            assert run_ly(monkeypatch, '-o', str(output), 'reformat', str(path)) == 0
            assert run_ly(monkeypatch, '-i', 'reformat', str(path)) == 0
            assert path.read_bytes() == output.read_bytes(), source
