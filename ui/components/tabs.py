"""
Reusable TabWidget component with declarative props and optional standalone theming.
"""

from typing import Callable, Optional, Sequence, Tuple, Union
from PyQt5.QtCore import Qt, QEvent, QSize, QTimer
from PyQt5.QtGui import QFont, QIcon
from PyQt5.QtWidgets import QFrame, QScrollArea, QStackedWidget, QTabWidget, QWidget


TabItem = Union[
    Tuple[QWidget, str],
    Tuple[QWidget, str, QIcon],
    Tuple[QWidget, str, QIcon, str],
]


class AppTabWidget(QTabWidget):
    """Themed, prop-driven QTabWidget for editor, side-panel, and detail tabs."""

    def __init__(
        self,
        tabs: Optional[Sequence[TabItem]] = None,
        parent: Optional[QWidget] = None,
        *,
        closable: bool = False,
        movable: bool = False,
        document_mode: bool = False,
        tab_position: QTabWidget.TabPosition = QTabWidget.North,
        uses_scroll_buttons: bool = True,
        elide_mode: Optional[Qt.TextElideMode] = None,
        font: Optional[QFont] = None,
        current_index: Optional[int] = None,
        is_dark: Optional[bool] = None,
        on_current_changed: Optional[Callable[[int], None]] = None,
        on_tab_close_requested: Optional[Callable[[int], None]] = None,
        object_name: Optional[str] = None,
    ):
        super().__init__(parent)
        self._is_dark = is_dark
        self._uses_scroll_buttons = uses_scroll_buttons

        self.setTabsClosable(closable)
        self.setMovable(movable)
        self.setDocumentMode(document_mode)
        self.setTabPosition(tab_position)
        self.setUsesScrollButtons(False)
        if elide_mode is not None:
            self.setElideMode(elide_mode)
        if font is not None:
            self.setFont(font)
        if object_name is not None:
            self.setObjectName(object_name)

        self.tabBar().setCursor(Qt.PointingHandCursor)
        self.tabBar().setExpanding(False)

        self._tab_scroll_area = QScrollArea(self)
        self._tab_scroll_area.setFrameShape(QFrame.NoFrame)
        self._tab_scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self._tab_scroll_area.setHorizontalScrollBarPolicy(
            Qt.ScrollBarAsNeeded if uses_scroll_buttons else Qt.ScrollBarAlwaysOff
        )
        self._tab_scroll_area.setWidgetResizable(False)
        self._tab_scroll_area.setStyleSheet("QScrollArea { background: transparent; border: none; }")
        self._tab_scroll_area.viewport().setAutoFillBackground(False)
        self.tabBar().setParent(self._tab_scroll_area)
        self._tab_scroll_area.setWidget(self.tabBar())
        self.tabBar().installEventFilter(self)
        self._tab_scroll_area.installEventFilter(self)
        self._tab_scroll_area.viewport().installEventFilter(self)

        self.currentChanged.connect(self._ensure_current_tab_visible)

        if tabs:
            self.set_tabs(tabs)
        if current_index is not None and 0 <= current_index < self.count():
            self.setCurrentIndex(current_index)

        if on_current_changed is not None:
            self.currentChanged.connect(on_current_changed)
        if on_tab_close_requested is not None:
            self.tabCloseRequested.connect(on_tab_close_requested)

        if is_dark is not None:
            self.set_dark_mode(is_dark)

        self._layout_tabs()

    def _layout_tabs(self) -> None:
        """Positions the scrollable tab bar and shifts the pane when the horizontal scrollbar is shown."""
        if not hasattr(self, "_tab_scroll_area"):
            return
        hbar = self._tab_scroll_area.horizontalScrollBar()
        saved_scroll = hbar.value()

        tb = self.tabBar()
        tb_hint = tb.sizeHint()
        cw_right = self.cornerWidget(Qt.TopRightCorner)
        cw_right_w = cw_right.sizeHint().width() if cw_right and cw_right.isVisible() else 0
        avail_w = max(0, self.width() - cw_right_w)

        tb_w = max(avail_w, tb_hint.width())
        tb_h = tb_hint.height()
        tb.setFixedSize(tb_w, tb_h)

        need_sb = (
            self._tab_scroll_area.horizontalScrollBarPolicy() != Qt.ScrollBarAlwaysOff
            and tb_hint.width() > avail_w
        )
        sb_h = hbar.sizeHint().height() if need_sb else 0
        scroll_h = tb_h + sb_h

        if self.tabPosition() == QTabWidget.South:
            self._tab_scroll_area.setGeometry(0, max(0, self.height() - scroll_h), avail_w, scroll_h)
        else:
            self._tab_scroll_area.setGeometry(0, 0, avail_w, scroll_h)

        stacked = self.findChild(QStackedWidget)
        if stacked is not None:
            r = stacked.geometry()
            margin = max(0, r.x())
            if self.tabPosition() == QTabWidget.South:
                stacked.setGeometry(margin, margin, max(0, self.width() - 2 * margin), max(0, self.height() - scroll_h - margin))
            else:
                stacked.setGeometry(margin, scroll_h + margin, max(0, self.width() - 2 * margin), max(0, self.height() - scroll_h - 2 * margin))

        if saved_scroll > 0 and hbar.maximum() > 0:
            hbar.setValue(min(saved_scroll, hbar.maximum()))

    def minimumSizeHint(self) -> QSize:
        hint = super().minimumSizeHint()
        if hasattr(self, "_tab_scroll_area") and getattr(self, "_uses_scroll_buttons", True):
            stacked = self.findChild(QStackedWidget)
            stacked_min_w = stacked.minimumSizeHint().width() if stacked else 0
            hint.setWidth(max(120, stacked_min_w))
        return hint

    def sizeHint(self) -> QSize:
        hint = super().sizeHint()
        if hasattr(self, "_tab_scroll_area") and getattr(self, "_uses_scroll_buttons", True):
            stacked = self.findChild(QStackedWidget)
            stacked_w = stacked.sizeHint().width() if stacked else 0
            hint.setWidth(max(200, stacked_w))
        return hint

    def _ensure_current_tab_visible(self, index: int) -> None:
        """Scrolls the tab bar so the entire newly selected tab header is visible."""
        if not hasattr(self, "_tab_scroll_area") or index < 0:
            return
        rect = self.tabBar().tabRect(index)
        if rect.isValid():
            self._tab_scroll_area.ensureVisible(rect.right(), rect.center().y(), 12, 0)
            self._tab_scroll_area.ensureVisible(rect.left(), rect.center().y(), 12, 0)

    def eventFilter(self, obj, ev: QEvent) -> bool:
        if ev.type() == QEvent.Wheel and hasattr(self, "_tab_scroll_area"):
            if obj in (self.tabBar(), self._tab_scroll_area, self._tab_scroll_area.viewport()):
                delta = ev.angleDelta().y() or ev.angleDelta().x()
                if delta != 0:
                    hbar = self._tab_scroll_area.horizontalScrollBar()
                    hbar.setValue(hbar.value() - delta)
                    ev.accept()
                    return True
        return super().eventFilter(obj, ev)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._layout_tabs()

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self._layout_tabs()
        QTimer.singleShot(0, lambda: self._ensure_current_tab_visible(self.currentIndex()))

    def tabInserted(self, index: int) -> None:
        super().tabInserted(index)
        self._layout_tabs()
        self._ensure_current_tab_visible(self.currentIndex())

    def tabRemoved(self, index: int) -> None:
        super().tabRemoved(index)
        self._layout_tabs()

    def setTabText(self, index: int, text: str) -> None:
        super().setTabText(index, text)
        self._layout_tabs()

    def setCornerWidget(self, widget: Optional[QWidget], corner: Qt.Corner = Qt.TopRightCorner) -> None:
        super().setCornerWidget(widget, corner)
        self._layout_tabs()

    def event(self, ev: QEvent) -> bool:
        res = super().event(ev)
        if ev.type() == QEvent.LayoutRequest:
            self._layout_tabs()
        return res

    def set_tabs(self, tabs: Sequence[TabItem]) -> None:
        """Replaces all tabs from (widget, label[, icon[, tooltip]]) tuples."""
        self.clear()
        for item in tabs:
            widget = item[0]
            label = item[1]
            icon = item[2] if len(item) >= 3 else None
            tooltip = item[3] if len(item) >= 4 else None
            idx = self.addTab(widget, icon, label) if icon is not None else self.addTab(widget, label)
            if tooltip:
                self.setTabToolTip(idx, tooltip)

    def ensure_tab(
        self,
        widget: QWidget,
        label: str,
        icon: Optional[QIcon] = None,
        index: Optional[int] = None,
    ) -> int:
        """Ensures `widget` is present as a tab and returns its index."""
        existing = self.indexOf(widget)
        if existing != -1:
            if icon is not None:
                self.setTabIcon(existing, icon)
            return existing
        if index is not None and 0 <= index <= self.count():
            idx = self.insertTab(index, widget, icon, label) if icon is not None else self.insertTab(index, widget, label)
        else:
            idx = self.addTab(widget, icon, label) if icon is not None else self.addTab(widget, label)
        return idx

    def remove_tab_widget(self, widget: QWidget) -> bool:
        """Removes `widget` tab if present; returns True if removed."""
        idx = self.indexOf(widget)
        if idx == -1:
            return False
        self.removeTab(idx)
        return True

    def set_dark_mode(self, is_dark: bool) -> None:
        """Applies explicit light or dark styling when used outside global stylesheets."""
        self._is_dark = is_dark
        if is_dark:
            pane_bg = "#1e1e2e"
            pane_border = "#313244"
            tab_bg = "#181825"
            tab_fg = "#a6adc8"
            sel_bg = "#1e1e2e"
            sel_fg = "#cdd6f4"
            accent = "#89b4fa"
            hover_bg = "#313244"
        else:
            pane_bg = "#ffffff"
            pane_border = "#e2e8f0"
            tab_bg = "#edf2f7"
            tab_fg = "#4a5568"
            sel_bg = "#ffffff"
            sel_fg = "#1a202c"
            accent = "#3182ce"
            hover_bg = "#e2e8f0"

        self.setStyleSheet(
            f"""
            QTabWidget::tab-bar {{
                left: 6px;
            }}
            QTabWidget::pane {{
                border: 1px solid {pane_border};
                background-color: {pane_bg};
                border-radius: 3px;
            }}
            QTabBar::tab {{
                background-color: {tab_bg};
                color: {tab_fg};
                margin-left: 0px;
                padding: 8px 22px 8px 18px;
                margin-right: 2px;
                border-top-left-radius: 3px;
                border-top-right-radius: 3px;
                font-weight: 500;
            }}
            QTabBar::tab:selected {{
                background-color: {sel_bg};
                color: {sel_fg};
                border-top: 2px solid {accent};
                border-left: 1px solid {pane_border};
                border-right: 1px solid {pane_border};
            }}
            QTabBar::tab:hover:!selected {{
                background-color: {hover_bg};
            }}
            """
        )
