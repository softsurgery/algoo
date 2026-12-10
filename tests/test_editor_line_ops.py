"""
Unit tests for VS Code-style line operations and multi-cursor in AlgoCodeEditor:
- Alt + Up / Alt + Down: move current line or selected lines up/down
- Shift + Alt + Up / Shift + Alt + Down: add cursor on line above/below for multi-line editing
"""

import unittest
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QKeyEvent, QTextCursor
from PyQt5.QtCore import Qt
from ui.editor import AlgoCodeEditor

app = QApplication.instance() or QApplication([])


class TestEditorLineOps(unittest.TestCase):
    def setUp(self):
        self.editor = AlgoCodeEditor()

    def _send_key(self, key, modifiers=Qt.NoModifier, text=""):
        event = QKeyEvent(QKeyEvent.KeyPress, key, modifiers, text)
        self.editor.keyPressEvent(event)

    def test_move_single_line_up_and_down(self):
        self.editor.setPlainText("line 1\nline 2\nline 3")
        c = self.editor.textCursor()
        c.setPosition(len("line 1\n") + 3)
        self.editor.setTextCursor(c)

        # Alt + Up -> line 2 moves to top, cursor stays on line 2 at col 3
        self._send_key(Qt.Key_Up, Qt.AltModifier)
        self.assertEqual(self.editor.toPlainText(), "line 2\nline 1\nline 3")
        self.assertEqual(self.editor.textCursor().blockNumber(), 0)
        self.assertEqual(self.editor.textCursor().positionInBlock(), 3)

        # Alt + Up at top -> no-op
        self._send_key(Qt.Key_Up, Qt.AltModifier)
        self.assertEqual(self.editor.toPlainText(), "line 2\nline 1\nline 3")
        self.assertEqual(self.editor.textCursor().blockNumber(), 0)

        # Alt + Down twice -> moves to bottom
        self._send_key(Qt.Key_Down, Qt.AltModifier)
        self.assertEqual(self.editor.toPlainText(), "line 1\nline 2\nline 3")
        self.assertEqual(self.editor.textCursor().blockNumber(), 1)

        self._send_key(Qt.Key_Down, Qt.AltModifier)
        self.assertEqual(self.editor.toPlainText(), "line 1\nline 3\nline 2")
        self.assertEqual(self.editor.textCursor().blockNumber(), 2)
        self.assertEqual(self.editor.textCursor().positionInBlock(), 3)

        # Alt + Down at bottom -> no-op
        self._send_key(Qt.Key_Down, Qt.AltModifier)
        self.assertEqual(self.editor.toPlainText(), "line 1\nline 3\nline 2")
        self.assertEqual(self.editor.textCursor().blockNumber(), 2)

    def test_move_multiline_selection(self):
        self.editor.setPlainText("aaa\nbbb\nccc\nddd")
        c = self.editor.textCursor()
        start = len("aaa\n") + 1
        end = len("aaa\nbbb\n") + 2
        c.setPosition(start)
        c.setPosition(end, QTextCursor.KeepAnchor)
        self.editor.setTextCursor(c)

        self._send_key(Qt.Key_Up, Qt.AltModifier)
        self.assertEqual(self.editor.toPlainText(), "bbb\nccc\naaa\nddd")
        self.assertEqual(self.editor.textCursor().selectedText(), "bb\u2029cc")

        self._send_key(Qt.Key_Down, Qt.AltModifier)
        self._send_key(Qt.Key_Down, Qt.AltModifier)
        self.assertEqual(self.editor.toPlainText(), "aaa\nddd\nbbb\nccc")
        self.assertEqual(self.editor.textCursor().selectedText(), "bb\u2029cc")

    def test_shift_alt_multicursor_typing_and_arrows(self):
        self.editor.setPlainText("var a\nvar b\nvar c")
        c = self.editor.textCursor()
        c.setPosition(0)
        self.editor.setTextCursor(c)

        # Shift + Alt + Down twice -> 3 cursors (lines 0, 1, 2)
        self._send_key(Qt.Key_Down, Qt.ShiftModifier | Qt.AltModifier)
        self._send_key(Qt.Key_Down, Qt.ShiftModifier | Qt.AltModifier)
        self.assertTrue(self.editor.has_multi_cursors())
        self.assertEqual(len(self.editor._extra_cursors), 2)

        # Type "my_" on all 3 lines at once
        for ch in "my_":
            self._send_key(ord(ch), Qt.NoModifier, ch)
        self.assertEqual(self.editor.toPlainText(), "my_var a\nmy_var b\nmy_var c")

        # Move to End of line with End key and append " <- 0"
        self._send_key(Qt.Key_End)
        for ch in " <- 0":
            self._send_key(ord(ch), Qt.NoModifier, ch)
        self.assertEqual(self.editor.toPlainText(), "my_var a <- 0\nmy_var b <- 0\nmy_var c <- 0")

        # Select last char with Shift + Left and delete with Backspace
        self._send_key(Qt.Key_Left, Qt.ShiftModifier)
        self._send_key(Qt.Key_Backspace)
        self.assertEqual(self.editor.toPlainText(), "my_var a <- \nmy_var b <- \nmy_var c <- ")

        # Escape clears extra cursors
        self._send_key(Qt.Key_Escape)
        self.assertFalse(self.editor.has_multi_cursors())

    def test_shift_alt_up_multicursor(self):
        self.editor.setPlainText("one\ntwo\nthree")
        c = self.editor.textCursor()
        # Start at end of "three"
        c.setPosition(len("one\ntwo\nthree"))
        self.editor.setTextCursor(c)

        self._send_key(Qt.Key_Up, Qt.ShiftModifier | Qt.AltModifier)
        self._send_key(Qt.Key_Up, Qt.ShiftModifier | Qt.AltModifier)
        self.assertEqual(len(self.editor._extra_cursors), 2)

        self._send_key(Qt.Key_Exclam, Qt.NoModifier, "!")
        self.assertEqual(self.editor.toPlainText(), "one!\ntwo!\nthree!")

    def test_undo_single_step_move(self):
        self.editor.setPlainText("one\ntwo\nthree")
        c = self.editor.textCursor()
        c.setPosition(len("one\n"))
        self.editor.setTextCursor(c)

        self._send_key(Qt.Key_Up, Qt.AltModifier)
        self.assertEqual(self.editor.toPlainText(), "two\none\nthree")

        self.editor.undo()
        self.assertEqual(self.editor.toPlainText(), "one\ntwo\nthree")


if __name__ == "__main__":
    unittest.main()
