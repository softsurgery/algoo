"""
Algorithm Code Editor with Syntax Highlighting, Line Numbers,
Auto-Indentation, and Error/Step Line Highlighting.
"""

import re
from PyQt5.QtWidgets import QWidget, QPlainTextEdit, QTextEdit, QApplication
from PyQt5.QtGui import (
    QColor, QTextFormat, QPainter, QFont, QSyntaxHighlighter,
    QTextCharFormat, QTextCursor
)
from PyQt5.QtCore import Qt, QRect, QSize, QTimer

from ui.editor_themes import (
    DEFAULT_SYNTAX_COLORS_DARK,
    DEFAULT_SYNTAX_COLORS_LIGHT,
    SYNTAX_PRESETS,
    get_syntax_preset,
    get_default_syntax_colors,
)


class AlgoHighlighter(QSyntaxHighlighter):
    """Syntax Highlighter for Algorithmic Code."""

    def __init__(self, parent=None, is_dark=False, custom_colors=None):
        super().__init__(parent)
        self.is_dark = is_dark
        self.custom_colors = custom_colors or {}
        self.highlighting_rules = []
        self._setup_formats()
        self._build_rules()

    def set_custom_colors(self, custom_colors: dict):
        self.custom_colors = custom_colors or {}
        self._setup_formats()
        self._build_rules()
        self.rehighlight()

    def set_dark_mode(self, is_dark: bool, custom_colors: dict = None):
        self.is_dark = is_dark
        if custom_colors is not None:
            self.custom_colors = custom_colors
        self._setup_formats()
        self._build_rules()
        self.rehighlight()

    def _setup_formats(self):
        palette = dict(DEFAULT_SYNTAX_COLORS_DARK if self.is_dark else DEFAULT_SYNTAX_COLORS_LIGHT)
        if self.custom_colors:
            palette.update(self.custom_colors)

        self.fmt_keyword = QTextCharFormat()
        self.fmt_keyword.setFontWeight(QFont.Bold)
        self.fmt_keyword.setForeground(QColor(palette["keyword"]))

        self.fmt_control = QTextCharFormat()
        self.fmt_control.setFontWeight(QFont.Bold)
        self.fmt_control.setForeground(QColor(palette["control"]))

        self.fmt_type = QTextCharFormat()
        self.fmt_type.setFontWeight(QFont.DemiBold)
        self.fmt_type.setForeground(QColor(palette["type"]))

        self.fmt_builtin = QTextCharFormat()
        self.fmt_builtin.setForeground(QColor(palette["builtin"]))

        self.fmt_operator = QTextCharFormat()
        self.fmt_operator.setFontWeight(QFont.Bold)
        self.fmt_operator.setForeground(QColor(palette["operator"]))

        self.fmt_literal = QTextCharFormat()
        self.fmt_literal.setForeground(QColor(palette["literal"]))

        self.fmt_string = QTextCharFormat()
        self.fmt_string.setForeground(QColor(palette["string"]))

        self.fmt_comment = QTextCharFormat()
        self.fmt_comment.setFontItalic(True)
        self.fmt_comment.setForeground(QColor(palette["comment"]))

    def _build_rules(self):
        self.highlighting_rules = []

        # Block & structure keywords
        keywords = [
            r'\bALGORITHME\b', r'\bDEBUT\b', r'\bDÉBUT\b', r'\bFIN\b',
            r'\bFonction\b', r'\bProcédure\b', r'\bProcedure\b', r'\bRetourner\b',
            r'\bTableau\s+de\s+déclaration\s+des\s+objets(?:\s+globaux|\s+locaux)?\b',
            r'\bDéclaration\s+des\s+objets(?:\s+globaux|\s+locaux)?\b',
            r'\bTableau\s+de\s+déclaration\s+des\s+nouveaux\s+types\b',
            r'\bDéclaration\s+des\s+nouveaux\s+types\b',
            r'\bTDOG\b', r'\bTDOL\b', r'\bTDO\b', r'\bTDNT\b'
        ]
        for pattern in keywords:
            rule = (re.compile(pattern, re.IGNORECASE), self.fmt_keyword)
            self.highlighting_rules.append(rule)

        # Control keywords
        control_keywords = [
            r'\bSi\b', r'\bAlors\b', r'\bSinon\b', r'\bSinon\s*Si\b', r'\bFinSi\b', r'\bFin\s*Si\b',
            r'\bSelon\b', r'\bFin\s*Selon\b', r'\bFinSelon\b',
            r'\bPour\b', r'\bde\b', r'\bà\b', r'\ba\b', r'\bPas\b', r'\bFaire\b', r'\bFin\s*Pour\b', r'\bFinPour\b',
            r'\bTant\s*que\b', r'\bFin\s*Tant\s*que\b', r'\bFinTantQue\b',
            r'\bRépéter\b', r'\bRepeter\b', r'\bJusqu[\'’]à\b', r'\bJusqu[\'’]a\b'
        ]
        for pattern in control_keywords:
            rule = (re.compile(pattern, re.IGNORECASE), self.fmt_control)
            self.highlighting_rules.append(rule)

        # Types
        types = [
            r'\bEntier\b', r'\bRéel\b', r'\bReel\b', r'\bBooléen\b', r'\bBooleen\b',
            r'\bCaractère\b', r'\bCaractere\b', r'\bChaîne\s+de\s+caractères\b',
            r'\bChaîne\b', r'\bChaine\b', r'\bTableau\b', r'\bEnregistrement\b',
            r'\bFichier\s+Texte\b', r'\bFichier\b'
        ]
        for pattern in types:
            rule = (re.compile(pattern, re.IGNORECASE), self.fmt_type)
            self.highlighting_rules.append(rule)

        # Predefined functions and I/O
        builtins = [
            r'\bLire\b', r'\bLire_ligne\b', r'\bEcrire\b', r'\bÉcrire\b',
            r'\bEcrire_nl\b', r'\bÉcrire_nl\b',
            r'\bArrondi\b', r'\bRacineCarré\b', r'\bRacineCarre\b', r'\bAléa\b', r'\bAlea\b',
            r'\bEnt\b', r'\bAbs\b', r'\bOrd\b', r'\bChr\b', r'\bLong\b', r'\bPos\b',
            r'\bConvch\b', r'\bEstnum\b', r'\bValeur\b', r'\bSous_chaine\b',
            r'\bEffacer\b', r'\bMajus\b', r'\bOuvrir\b', r'\bFermer\b', r'\bFin_fichier\b'
        ]
        for pattern in builtins:
            rule = (re.compile(pattern, re.IGNORECASE), self.fmt_builtin)
            self.highlighting_rules.append(rule)

        # Algorithmic Operators
        operators = [
            r'<-', r'←', r'\uf0e7', r'', r':=',
            r'\bDiv\b', r'\bMod\b', r'\bEt\b', r'\bOu\b', r'\bNon\b', r'\bdans\b',
            r'≠', r'<>', r'≤', r'<=', r'≥', r'>=', r'', r'∈'
        ]
        for pattern in operators:
            rule = (re.compile(pattern, re.IGNORECASE), self.fmt_operator)
            self.highlighting_rules.append(rule)

        # Literals (Vrai, Faux, numbers)
        literals = [
            r'\bVrai\b', r'\bFaux\b',
            r'\b[0-9]+(?:\.[0-9]+)?\b'
        ]
        for pattern in literals:
            rule = (re.compile(pattern, re.IGNORECASE), self.fmt_literal)
            self.highlighting_rules.append(rule)

    def highlightBlock(self, text: str):
        # Apply standard rules
        for pattern, fmt in self.highlighting_rules:
            for match in pattern.finditer(text):
                start = match.start()
                length = match.end() - start
                self.setFormat(start, length, fmt)

        # Strings ("..." or '...')
        string_pattern = re.compile(r'("[^"\\]*(?:\\.[^"\\]*)*"|\'[^\'\\]*(?:\\.[^\'\\]*)*\')')
        for match in string_pattern.finditer(text):
            self.setFormat(match.start(), match.end() - match.start(), self.fmt_string)

        # Comments (# ...)
        comment_pattern = re.compile(r'#.*')
        for match in comment_pattern.finditer(text):
            self.setFormat(match.start(), match.end() - match.start(), self.fmt_comment)


class LineNumberArea(QWidget):
    def __init__(self, editor):
        super().__init__(editor)
        self.editor = editor

    def sizeHint(self):
        return QSize(self.editor.line_number_area_width(), 0)

    def paintEvent(self, event):
        self.editor.line_number_area_paint_event(event)


class AlgoCodeEditor(QPlainTextEdit):
    def __init__(self, parent=None, is_dark=False):
        super().__init__(parent)
        self.is_dark = is_dark
        self.line_number_area = LineNumberArea(self)
        self.highlighter = AlgoHighlighter(self.document(), is_dark=is_dark)

        # Font configuration - Crisp modern monospace
        font = QFont("JetBrains Mono", 11)
        font.setStyleHint(QFont.Monospace)
        if not font.exactMatch():
            font = QFont("Consolas", 11)
            if not font.exactMatch():
                font = QFont("Courier New", 11)
        self.setFont(font)
        self.setTabStopDistance(self.fontMetrics().horizontalAdvance(' ') * 4)

        self.current_error_line = None
        self.current_exec_line = None
        self._extra_cursors = []
        self._multi_cursor_target_col = None
        self._multi_cursor_visible = True
        self._default_cursor_width = self.cursorWidth()
        self._multi_cursor_blink_timer = QTimer(self)
        self._multi_cursor_blink_timer.timeout.connect(self._toggle_multi_cursor_blink)

        self.blockCountChanged.connect(self.update_line_number_area_width)
        self.updateRequest.connect(self.update_line_number_area)
        self.cursorPositionChanged.connect(self.highlight_current_line)

        self.update_line_number_area_width(0)
        self.highlight_current_line()

    def set_dark_mode(self, is_dark: bool, custom_colors: dict = None):
        self.is_dark = is_dark
        self.highlighter.set_dark_mode(is_dark, custom_colors)
        self.highlight_current_line()
        self.line_number_area.update()

    def apply_settings(self, settings: dict = None, custom_colors: dict = None):
        """Applies font family, size, tab width, line number visibility, and custom colors."""
        if settings:
            family = settings.get("font_family")
            size = settings.get("font_size", 11)
            if family:
                f = QFont(family, size)
                f.setStyleHint(QFont.Monospace)
                self.setFont(f)

            self.tab_size = settings.get("tab_size", 4)
            self.setTabStopDistance(self.fontMetrics().horizontalAdvance(' ') * self.tab_size)

            self.show_line_numbers = settings.get("show_line_numbers", True)
            self.line_number_area.setVisible(self.show_line_numbers)
            if not self.show_line_numbers:
                self.setViewportMargins(0, 0, 0, 0)
            else:
                self.update_line_number_area_width(0)

            self.highlight_line_enabled = settings.get("highlight_current_line", True)
            self.highlight_current_line()

        if custom_colors is not None:
            self.highlighter.set_custom_colors(custom_colors)

    def line_number_area_width(self):
        digits = 1
        m = max(1, self.blockCount())
        while m >= 10:
            m //= 10
            digits += 1
        space = 15 + self.fontMetrics().horizontalAdvance('9') * digits
        return space

    def update_line_number_area_width(self, _):
        self.setViewportMargins(self.line_number_area_width(), 0, 0, 0)

    def update_line_number_area(self, rect, dy):
        if dy:
            self.line_number_area.scroll(0, dy)
        else:
            self.line_number_area.update(0, rect.y(), self.line_number_area.width(), rect.height())
        if rect.contains(self.viewport().rect()):
            self.update_line_number_area_width(0)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        cr = self.contentsRect()
        self.line_number_area.setGeometry(
            QRect(cr.left(), cr.top(), self.line_number_area_width(), cr.height())
        )

    def highlight_current_line(self):
        extra_selections = []

        if not self.isReadOnly() and getattr(self, "highlight_line_enabled", True):
            selection = QTextEdit.ExtraSelection()
            line_color = QColor("#313244") if self.is_dark else QColor("#f1f5f9")
            selection.format.setBackground(line_color)
            selection.format.setProperty(QTextFormat.FullWidthSelection, True)
            selection.cursor = self.textCursor()
            selection.cursor.clearSelection()
            extra_selections.append(selection)

        # Highlight error line if any
        if self.current_error_line is not None:
            err_sel = QTextEdit.ExtraSelection()
            err_color = QColor("#552732") if self.is_dark else QColor("#ffe3e3")
            err_sel.format.setBackground(err_color)
            err_sel.format.setProperty(QTextFormat.FullWidthSelection, True)
            cursor = QTextCursor(self.document().findBlockByNumber(self.current_error_line - 1))
            err_sel.cursor = cursor
            extra_selections.append(err_sel)

        # Highlight step line if any
        if self.current_exec_line is not None:
            exec_sel = QTextEdit.ExtraSelection()
            exec_color = QColor("#1a3328") if self.is_dark else QColor("#d3f9d8")
            exec_sel.format.setBackground(exec_color)
            exec_sel.format.setProperty(QTextFormat.FullWidthSelection, True)
            cursor = QTextCursor(self.document().findBlockByNumber(self.current_exec_line - 1))
            exec_sel.cursor = cursor
            extra_selections.append(exec_sel)

        # Highlight multi-cursor selections if any
        if self._extra_cursors:
            sel_color = self.palette().highlight().color()
            sel_color.setAlpha(90)
            for c in self._extra_cursors:
                if c.hasSelection():
                    mc_sel = QTextEdit.ExtraSelection()
                    mc_sel.format.setBackground(sel_color)
                    mc_sel.cursor = QTextCursor(c)
                    extra_selections.append(mc_sel)

        self.setExtraSelections(extra_selections)

    def _toggle_multi_cursor_blink(self):
        if not self._extra_cursors:
            self._multi_cursor_blink_timer.stop()
            return
        self._multi_cursor_visible = not self._multi_cursor_visible
        self.viewport().update()

    def _reset_multi_cursor_blink(self):
        self._multi_cursor_visible = True
        flash_ms = QApplication.cursorFlashTime()
        if flash_ms > 0:
            self._multi_cursor_blink_timer.start(flash_ms // 2)
        else:
            self._multi_cursor_blink_timer.stop()

    def paintEvent(self, event):
        super().paintEvent(event)
        if self._extra_cursors and self._multi_cursor_visible:
            painter = QPainter(self.viewport())
            caret_color = QColor("#cdd6f4") if self.is_dark else QColor("#1e293b")
            cw = max(1, self._default_cursor_width)
            for c in [self.textCursor()] + self._extra_cursors:
                r = self.cursorRect(c)
                painter.fillRect(QRect(r.left(), r.top(), cw, r.height()), caret_color)
            painter.end()

    def has_multi_cursors(self) -> bool:
        return bool(self._extra_cursors)

    def clear_multi_cursors(self):
        if self._extra_cursors or self._multi_cursor_target_col is not None:
            self._extra_cursors = []
            self._multi_cursor_target_col = None
            self._multi_cursor_visible = True
            self._multi_cursor_blink_timer.stop()
            self.setCursorWidth(self._default_cursor_width)
            self.highlight_current_line()
            self.viewport().update()

    def add_cursor_at_line(self, direction: int):
        """Adds a cursor on the line above (-1) or below (+1) for multi-line editing."""
        if direction not in (-1, 1):
            return
        doc = self.document()
        primary = self.textCursor()
        if self._multi_cursor_target_col is None:
            self._multi_cursor_target_col = primary.positionInBlock()

        all_cursors = [primary] + self._extra_cursors
        block_nos = [c.blockNumber() for c in all_cursors]
        target_no = min(block_nos) - 1 if direction < 0 else max(block_nos) + 1
        if target_no < 0 or target_no >= doc.blockCount():
            return

        target_block = doc.findBlockByNumber(target_no)
        col = min(self._multi_cursor_target_col, len(target_block.text()))
        new_c = QTextCursor(target_block)
        new_c.setPosition(target_block.position() + col)
        self._extra_cursors.append(new_c)
        self.setCursorWidth(0)
        self._reset_multi_cursor_blink()
        self.highlight_current_line()
        self.viewport().update()

    def add_cursor_at_pos(self, pos):
        """Adds an extra cursor at the given widget coordinate."""
        clicked = self.cursorForPosition(pos)
        existing = {self.textCursor().position()} | {c.position() for c in self._extra_cursors}
        if clicked.position() not in existing:
            self._extra_cursors.append(clicked)
            self._multi_cursor_target_col = None
            self.setCursorWidth(0)
            self._reset_multi_cursor_blink()
            self.highlight_current_line()
            self.viewport().update()

    def mousePressEvent(self, event):
        mods = event.modifiers()
        if (mods & Qt.ShiftModifier) and (mods & Qt.AltModifier) and event.button() == Qt.LeftButton:
            self.add_cursor_at_pos(event.pos())
            event.accept()
            return
        if event.button() == Qt.LeftButton and self._extra_cursors:
            self.clear_multi_cursors()
        super().mousePressEvent(event)

    def set_error_line(self, line_num):
        self.current_error_line = line_num
        self.highlight_current_line()
        if line_num is not None:
            self.goto_line(line_num)

    def set_exec_line(self, line_num):
        self.current_exec_line = line_num
        self.highlight_current_line()
        if line_num is not None:
            self.goto_line(line_num)

    def goto_line(self, line_num):
        block = self.document().findBlockByNumber(line_num - 1)
        if block.isValid():
            cursor = self.textCursor()
            cursor.setPosition(block.position())
            self.setTextCursor(cursor)
            self.ensureCursorVisible()

    def line_number_area_paint_event(self, event):
        painter = QPainter(self.line_number_area)
        bg_color = QColor("#181825") if self.is_dark else QColor("#f8fafc")
        fg_color = QColor("#6c7086") if self.is_dark else QColor("#94a3b8")
        current_line_fg = QColor("#89b4fa") if self.is_dark else QColor("#2563eb")

        painter.fillRect(event.rect(), bg_color)

        block = self.firstVisibleBlock()
        block_number = block.blockNumber()
        top = int(self.blockBoundingGeometry(block).translated(self.contentOffset()).top())
        bottom = top + int(self.blockBoundingRect(block).height())

        current_block_num = self.textCursor().blockNumber()

        while block.isValid() and top <= event.rect().bottom():
            if block.isVisible() and bottom >= event.rect().top():
                number = str(block_number + 1)
                f = QFont(self.font())
                if block_number == current_block_num:
                    painter.setPen(current_line_fg)
                    f.setBold(True)
                else:
                    painter.setPen(fg_color)
                    f.setBold(False)
                painter.setFont(f)

                painter.drawText(
                    0, top, self.line_number_area.width() - 6,
                    self.fontMetrics().height(), Qt.AlignRight, number
                )

            block = block.next()
            top = bottom
            bottom = top + int(self.blockBoundingRect(block).height())
            block_number += 1

    def toggle_comment(self):
        """Toggles line comment (#) on the current line or across selected lines."""
        cursor = self.textCursor()
        orig_block_no = cursor.blockNumber()
        orig_col = cursor.positionInBlock()
        has_selection = cursor.hasSelection()
        start_pos = cursor.selectionStart()
        end_pos = cursor.selectionEnd()

        cursor.beginEditBlock()

        start_block = self.document().findBlock(start_pos)
        end_block = self.document().findBlock(end_pos)

        # If selection ends at start of next block, don't include that block
        if end_pos > start_pos and end_pos == end_block.position():
            end_block = end_block.previous()

        blocks = []
        curr = start_block
        while curr.isValid():
            blocks.append(curr)
            if curr == end_block:
                break
            curr = curr.next()

        # Check if all non-empty lines are already commented with #
        all_commented = True
        has_content = False
        for b in blocks:
            txt = b.text().strip()
            if txt:
                has_content = True
                if not txt.startswith("#"):
                    all_commented = False
                    break

        delta_col = 0
        if has_content and all_commented:
            # Uncomment lines
            for b in blocks:
                text = b.text()
                m = re.match(r'^(\s*)#\s?(.*)$', text)
                if m:
                    new_text = m.group(1) + m.group(2)
                    removed_len = len(text) - len(new_text)
                    if b.blockNumber() == orig_block_no:
                        delta_col = -removed_len
                    c = QTextCursor(b)
                    c.movePosition(QTextCursor.StartOfBlock)
                    c.movePosition(QTextCursor.EndOfBlock, QTextCursor.KeepAnchor)
                    c.insertText(new_text)
        else:
            # Comment out lines
            for b in blocks:
                text = b.text()
                m = re.match(r'^(\s*)(.*)$', text)
                if m:
                    new_text = f"{m.group(1)}# {m.group(2)}"
                    added_len = len(new_text) - len(text)
                    if b.blockNumber() == orig_block_no:
                        delta_col = added_len
                    c = QTextCursor(b)
                    c.movePosition(QTextCursor.StartOfBlock)
                    c.movePosition(QTextCursor.EndOfBlock, QTextCursor.KeepAnchor)
                    c.insertText(new_text)

        cursor.endEditBlock()

        if not has_selection:
            target_block = self.document().findBlockByNumber(orig_block_no)
            if target_block.isValid():
                new_col = max(0, min(orig_col + delta_col, max(0, target_block.length() - 1)))
                new_cursor = self.textCursor()
                new_cursor.setPosition(target_block.position() + new_col)
                self.setTextCursor(new_cursor)

    def _selected_block_range(self, cursor: QTextCursor):
        """Returns (start_block_no, end_block_no) covered by cursor or its selection."""
        doc = self.document()
        start_pos = cursor.selectionStart()
        end_pos = cursor.selectionEnd()
        start_block = doc.findBlock(start_pos)
        end_block = doc.findBlock(end_pos)
        # If selection ends at the very start of the next block, exclude that trailing block
        if end_pos > start_pos and end_pos == end_block.position():
            end_block = end_block.previous()
        return start_block.blockNumber(), end_block.blockNumber()

    def _restore_cursor_positions(
        self, anchor_block_no: int, anchor_col: int, pos_block_no: int, pos_col: int, has_selection: bool
    ):
        """Restores cursor (and selection if active) using block numbers and column offsets."""
        doc = self.document()
        new_anchor_block = doc.findBlockByNumber(anchor_block_no)
        new_pos_block = doc.findBlockByNumber(pos_block_no)
        if not new_anchor_block.isValid() or not new_pos_block.isValid():
            return
        new_cursor = self.textCursor()
        new_cursor.setPosition(
            new_anchor_block.position() + min(anchor_col, len(new_anchor_block.text()))
        )
        if has_selection:
            new_cursor.setPosition(
                new_pos_block.position() + min(pos_col, len(new_pos_block.text())),
                QTextCursor.KeepAnchor,
            )
        self.setTextCursor(new_cursor)

    def move_lines(self, direction: int):
        """Moves the current line or selected lines up (-1) or down (+1)."""
        if direction not in (-1, 1):
            return
        cursor = self.textCursor()
        doc = self.document()
        start_no, end_no = self._selected_block_range(cursor)

        if direction < 0 and start_no == 0:
            return
        if direction > 0 and end_no >= doc.blockCount() - 1:
            return

        has_sel = cursor.hasSelection()
        anchor_b = doc.findBlock(cursor.anchor())
        pos_b = doc.findBlock(cursor.position())
        anchor_no = anchor_b.blockNumber()
        anchor_col = cursor.anchor() - anchor_b.position()
        pos_no = pos_b.blockNumber()
        pos_col = cursor.position() - pos_b.position()

        range_start = start_no - 1 if direction < 0 else start_no
        range_end = end_no if direction < 0 else end_no + 1

        lines = [doc.findBlockByNumber(i).text() for i in range(range_start, range_end + 1)]
        reordered = lines[1:] + [lines[0]] if direction < 0 else [lines[-1]] + lines[:-1]

        first_block = doc.findBlockByNumber(range_start)
        last_block = doc.findBlockByNumber(range_end)

        cursor.beginEditBlock()
        edit_cursor = QTextCursor(doc)
        edit_cursor.setPosition(first_block.position())
        edit_cursor.setPosition(last_block.position() + len(last_block.text()), QTextCursor.KeepAnchor)
        edit_cursor.insertText("\n".join(reordered))
        cursor.endEditBlock()

        self._restore_cursor_positions(
            anchor_no + direction, anchor_col, pos_no + direction, pos_col, has_sel
        )

    def duplicate_lines(self, direction: int):
        """Duplicates the current line or selected lines above (-1) or below (+1)."""
        if direction not in (-1, 1):
            return
        cursor = self.textCursor()
        doc = self.document()
        start_no, end_no = self._selected_block_range(cursor)

        has_sel = cursor.hasSelection()
        anchor_b = doc.findBlock(cursor.anchor())
        pos_b = doc.findBlock(cursor.position())
        anchor_no = anchor_b.blockNumber()
        anchor_col = cursor.anchor() - anchor_b.position()
        pos_no = pos_b.blockNumber()
        pos_col = cursor.position() - pos_b.position()

        lines = [doc.findBlockByNumber(i).text() for i in range(start_no, end_no + 1)]
        first_block = doc.findBlockByNumber(start_no)
        last_block = doc.findBlockByNumber(end_no)

        cursor.beginEditBlock()
        edit_cursor = QTextCursor(doc)
        edit_cursor.setPosition(first_block.position())
        edit_cursor.setPosition(last_block.position() + len(last_block.text()), QTextCursor.KeepAnchor)
        edit_cursor.insertText("\n".join(lines + lines))
        cursor.endEditBlock()

        shift = len(lines) if direction > 0 else 0
        self._restore_cursor_positions(
            anchor_no + shift, anchor_col, pos_no + shift, pos_col, has_sel
        )

    def _handle_multi_cursor_key(self, event) -> bool:
        """Handles navigation, selection, clipboard, and editing across all active cursors."""
        key = event.key()
        mods = event.modifiers()

        if key == Qt.Key_Escape:
            self.clear_multi_cursors()
            return True

        # Horizontal / line-bound navigation across all cursors (with optional Shift selection)
        nav_ops = {
            Qt.Key_Left: QTextCursor.WordLeft if (mods & Qt.ControlModifier) else QTextCursor.Left,
            Qt.Key_Right: QTextCursor.WordRight if (mods & Qt.ControlModifier) else QTextCursor.Right,
            Qt.Key_Home: QTextCursor.StartOfBlock,
            Qt.Key_End: QTextCursor.EndOfBlock,
        }
        if key in nav_ops and not (mods & Qt.AltModifier):
            move_mode = QTextCursor.KeepAnchor if (mods & Qt.ShiftModifier) else QTextCursor.MoveAnchor
            op = nav_ops[key]
            primary = self.textCursor()
            primary.movePosition(op, move_mode)
            for c in self._extra_cursors:
                c.movePosition(op, move_mode)
            self.setTextCursor(primary)
            self._multi_cursor_target_col = primary.positionInBlock()
            self._reset_multi_cursor_blink()
            self.highlight_current_line()
            self.viewport().update()
            return True

        # Up/Down without Alt exits multi-cursor mode and lets QPlainTextEdit navigate normally
        if key in (Qt.Key_Up, Qt.Key_Down) and not (mods & Qt.AltModifier):
            self.clear_multi_cursors()
            return False

        # Clipboard & undo/redo/select-all shortcuts
        if mods & Qt.ControlModifier:
            if key == Qt.Key_C:
                ordered = sorted([self.textCursor()] + self._extra_cursors, key=lambda c: c.position())
                parts = [c.selectedText().replace("\u2029", "\n") for c in ordered]
                QApplication.clipboard().setText("\n".join(parts))
                return True
            if key == Qt.Key_V:
                clip = QApplication.clipboard().text()
                lines = clip.splitlines()
                primary = self.textCursor()
                ordered_asc = sorted([primary] + self._extra_cursors, key=lambda c: c.position())
                per_cursor = lines if len(lines) == len(ordered_asc) else [clip] * len(ordered_asc)
                primary.beginEditBlock()
                for c, text_to_insert in reversed(list(zip(ordered_asc, per_cursor))):
                    c.insertText(text_to_insert)
                primary.endEditBlock()
                self.setTextCursor(primary)
                self._multi_cursor_target_col = primary.positionInBlock()
                self._reset_multi_cursor_blink()
                self.highlight_current_line()
                self.viewport().update()
                return True
            if key == Qt.Key_A:
                self.clear_multi_cursors()
                return False
            if key in (Qt.Key_Z, Qt.Key_Y):
                return False

        # Editing actions applied in reverse document order inside a single undo block
        primary = self.textCursor()
        ordered_desc = sorted([primary] + self._extra_cursors, key=lambda c: c.position(), reverse=True)

        if key == Qt.Key_Backspace:
            primary.beginEditBlock()
            for c in ordered_desc:
                if c.hasSelection():
                    c.removeSelectedText()
                else:
                    c.deletePreviousChar()
            primary.endEditBlock()
        elif key == Qt.Key_Delete:
            primary.beginEditBlock()
            for c in ordered_desc:
                if c.hasSelection():
                    c.removeSelectedText()
                else:
                    c.deleteChar()
            primary.endEditBlock()
        elif key in (Qt.Key_Return, Qt.Key_Enter):
            primary.beginEditBlock()
            for c in ordered_desc:
                c.insertText("\n")
            primary.endEditBlock()
        elif key == Qt.Key_Tab:
            primary.beginEditBlock()
            for c in ordered_desc:
                c.insertText("  ")
            primary.endEditBlock()
        elif event.text() and event.text().isprintable() and not (mods & (Qt.ControlModifier | Qt.AltModifier)):
            txt = event.text()
            primary.beginEditBlock()
            for c in ordered_desc:
                c.insertText(txt)
            primary.endEditBlock()
        else:
            return False

        self.setTextCursor(primary)
        self._multi_cursor_target_col = primary.positionInBlock()
        self._reset_multi_cursor_blink()
        self.highlight_current_line()
        self.viewport().update()
        return True

    def keyPressEvent(self, event):
        """Auto-indent on Enter, Ctrl +/- zoom, Ctrl+/ comment, Alt+Up/Down move, Shift+Alt+Up/Down multi-cursor."""
        mods = event.modifiers()
        if (mods & Qt.AltModifier) and not (mods & Qt.ControlModifier):
            if event.key() in (Qt.Key_Up, Qt.Key_Down):
                direction = -1 if event.key() == Qt.Key_Up else 1
                if mods & Qt.ShiftModifier:
                    self.add_cursor_at_line(direction)
                else:
                    if self._extra_cursors:
                        self.clear_multi_cursors()
                    self.move_lines(direction)
                event.accept()
                return

        if self._extra_cursors and self._handle_multi_cursor_key(event):
            event.accept()
            return

        if mods & Qt.ControlModifier:
            if event.key() == Qt.Key_Slash or event.text() == '/':
                self.toggle_comment()
                event.accept()
                return
            elif event.key() in (Qt.Key_Plus, Qt.Key_Equal) or event.text() in ('+', '='):
                self.zoom_in()
                event.accept()
                return
            elif event.key() == Qt.Key_Minus or event.text() == '-':
                self.zoom_out()
                event.accept()
                return
            elif event.key() == Qt.Key_0 or event.text() == '0':
                self.reset_zoom()
                event.accept()
                return

        if event.key() == Qt.Key_Return or event.key() == Qt.Key_Enter:
            cursor = self.textCursor()
            block_text = cursor.block().text()
            
            # Find current indentation
            indent_match = re.match(r'^(\s*)', block_text)
            current_indent = indent_match.group(1) if indent_match else ""

            # Check if block ended with an indent-trigger keyword
            stripped = block_text.strip().lower()
            triggers = ['alors', 'faire', 'debut', 'début', 'selon', 'répéter', 'repeter', 'sinon']
            increase = any(stripped.endswith(t) for t in triggers)

            super().keyPressEvent(event)

            new_indent = current_indent + ("  " if increase else "")
            if new_indent:
                self.insertPlainText(new_indent)
        else:
            super().keyPressEvent(event)

    def insert_indented_block(self, text: str):
        """Inserts text, applying the current line's leading indentation to subsequent lines."""
        if '\n' in text:
            cursor = self.textCursor()
            block_text = cursor.block().text()
            indent_match = re.match(r'^(\s*)', block_text)
            current_indent = indent_match.group(1) if indent_match else ""
            if current_indent:
                lines = text.split('\n')
                text = '\n'.join([lines[0]] + [current_indent + line for line in lines[1:]])
        self.insertPlainText(text)

    def wheelEvent(self, event):
        """Ctrl + Mouse Wheel zoom feature."""
        if event.modifiers() & Qt.ControlModifier:
            delta = event.angleDelta().y()
            if delta > 0:
                self.zoom_in()
            elif delta < 0:
                self.zoom_out()
            event.accept()
        else:
            super().wheelEvent(event)

    def zoom_in(self, delta=1):
        cur = self.font().pointSize()
        if cur <= 0:
            cur = 11
        if cur < 36:
            step = min(delta, 36 - cur)
            self.zoomIn(step)
            self.setTabStopDistance(self.fontMetrics().horizontalAdvance(' ') * 4)
            self.update_line_number_area_width(0)
            self.line_number_area.update()

    def zoom_out(self, delta=1):
        cur = self.font().pointSize()
        if cur <= 0:
            cur = 11
        if cur > 6:
            step = min(delta, cur - 6)
            self.zoomOut(step)
            self.setTabStopDistance(self.fontMetrics().horizontalAdvance(' ') * 4)
            self.update_line_number_area_width(0)
            self.line_number_area.update()

    def reset_zoom(self):
        cur = self.font().pointSize()
        if cur <= 0:
            cur = 11
        diff = 11 - cur
        if diff > 0:
            self.zoomIn(diff)
        elif diff < 0:
            self.zoomOut(-diff)
        self.setTabStopDistance(self.fontMetrics().horizontalAdvance(' ') * 4)
        self.update_line_number_area_width(0)
        self.line_number_area.update()
