"""
Quick Algorithmic Symbols & Snippets Insertion Bar.
Allows one-click insertion of official algorithmic symbols:
LT, LTE, GT, GTE, NEQ, MOD, DIV, IN, ASSIGN, control structures, and declaration tables (TDNT, TDOG, TDOL).
"""

from PyQt5.QtWidgets import (
    QWidget, QHBoxLayout, QPushButton, QLabel, QScrollArea, QFrame, QSizePolicy
)
from PyQt5.QtCore import pyqtSignal, Qt

from ui.components import AppCloseButton


class SymbolsBar(QWidget):
    insert_requested = pyqtSignal(str)
    close_requested = pyqtSignal()

    def __init__(self, parent=None, is_dark=False):
        super().__init__(parent)
        self.is_dark = is_dark
        self._setup_ui()

    def _setup_ui(self):
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)

        outer_layout = QHBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 6, 0)
        outer_layout.setSpacing(4)

        self.scroll_area = QScrollArea(self)
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.NoFrame)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.scroll_area.setMinimumWidth(0)
        self.scroll_area.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.scroll_area.setStyleSheet("QScrollArea { background: transparent; border: none; }")
        self.scroll_area.viewport().setAutoFillBackground(False)

        self.content_widget = QWidget()
        self.content_widget.setAutoFillBackground(False)
        self.content_widget.setStyleSheet("background: transparent;")

        layout = QHBoxLayout(self.content_widget)
        layout.setContentsMargins(6, 4, 6, 4)
        layout.setSpacing(4)

        self.lbl_sym = QLabel("Symboles :")
        layout.addWidget(self.lbl_sym)

        # Essential mathematical & algorithmic symbols: LT, LTE, GT, GTE, NEQ, MOD, DIV, IN, ASSIGN
        symbols = [
            ("LT", "<", "Strictement inférieur (<)"),
            ("LTE", "≤", "Inférieur ou égal (≤)"),
            ("GT", ">", "Strictement supérieur (>)"),
            ("GTE", "≥", "Supérieur ou égal (≥)"),
            ("NEQ", "≠", "Différent (≠ ou <>)"),
            ("MOD", " Mod ", "Reste division entière (Mod)"),
            ("DIV", " Div ", "Division entière (Div)"),
            ("IN", " ∈ ", "Appartient à un intervalle ou ensemble (∈)"),
            ("ASSIGN", "←", "Affectation (← ou <-)"),
        ]

        for label, text_to_insert, tooltip in symbols:
            self._add_button(layout, label, text_to_insert, tooltip)

        # Snippet separator
        self.sep = QLabel("|")
        layout.addWidget(self.sep)

        self.lbl_snip = QLabel("Structures :")
        layout.addWidget(self.lbl_snip)

        snippets = [
            ("SI", "Si condition Alors\n    \nFinSi", "Insérer Si ... FinSi"),
            ("POUR", "Pour i de 0 à n - 1 Faire\n    \nFin Pour", "Insérer boucle Pour"),
            ("TANTQUE", "Tant que condition Faire\n    \nFin Tant que", "Insérer boucle Tant que"),
            ("REPETER", "Répéter\n    \nJusqu'à condition", "Insérer boucle Répéter"),
            ("SELON", "Selon sélecteur\n    1 : \n    Sinon \nFin Selon", "Insérer Selon"),
        ]

        for label, text_to_insert, tooltip in snippets:
            self._add_button(layout, label, text_to_insert, tooltip)

        # Tables separator
        self.sep2 = QLabel("|")
        layout.addWidget(self.sep2)

        self.lbl_tables = QLabel("Tableaux :")
        layout.addWidget(self.lbl_tables)

        table_shortcuts = [
            ("TDNT", "Tableau de déclaration des nouveaux types\nType\nNomEnreg = Enregistrement\n    champ1 : Type1\n    champ2 : Type2\nFin Enregistrement\nTab = Tableau de 100 Entier\n", "Insérer TDNT (Nouveaux types / typedef : Enregistrement, Tableau)"),
            ("TDO", "Tableau de déclaration des objets\nObjet          Type / Nature\n", "Insérer TDO (Objets sous l'algorithme, sans sous-programme)"),
            ("TDOG", "Tableau de déclaration des objets globaux\nObjet          Type / Nature\n", "Insérer TDOG (Objets globaux sous l'algorithme)"),
            ("TDOL", "Tableau de déclaration des objets locaux\nObjet          Type / Nature\n", "Insérer TDOL (Objets locaux après le sous-programme)"),
        ]

        for label, text_to_insert, tooltip in table_shortcuts:
            self._add_button(layout, label, text_to_insert, tooltip)

        layout.addStretch()

        self.scroll_area.setWidget(self.content_widget)
        self.scroll_area.horizontalScrollBar().rangeChanged.connect(
            self._update_scroll_area_height
        )
        outer_layout.addWidget(self.scroll_area, 1)

        self.btn_close = AppCloseButton(
            self,
            tooltip="Masquer la barre de symboles",
            is_dark=self.is_dark,
            on_clicked=self.close_requested.emit,
        )
        outer_layout.addWidget(self.btn_close, 0, Qt.AlignVCenter)

        self.set_dark_mode(self.is_dark)
        self._update_scroll_area_height(0, 0)

    def _add_button(self, layout, label: str, text_to_insert: str, tooltip: str):
        """Creates a fixed-size symbol/snippet button and adds it to the bar layout."""
        btn = QPushButton(label)
        btn.setToolTip(tooltip)
        btn.setFixedHeight(26)
        btn.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        btn.setStyleSheet(
            "QPushButton { font-weight: bold; font-size: 11px; padding: 2px 6px; border-radius: 4px; }"
        )
        btn.clicked.connect(lambda _, t=text_to_insert: self.insert_requested.emit(t))
        layout.addWidget(btn)

    def _update_scroll_area_height(self, min_val: int, max_val: int):
        """Keeps the scroll area compact while reserving space for the horizontal scrollbar when needed."""
        content_height = self.content_widget.sizeHint().height()
        if max_val > min_val:
            sb_height = self.scroll_area.horizontalScrollBar().sizeHint().height()
            self.scroll_area.setFixedHeight(content_height + sb_height)
        else:
            self.scroll_area.setFixedHeight(content_height)
        self.updateGeometry()

    def set_dark_mode(self, is_dark: bool):
        self.is_dark = is_dark
        if is_dark:
            self.lbl_sym.setStyleSheet("font-weight: bold; color: #a6adc8; font-size: 11px;")
            self.sep.setStyleSheet("color: #45475a; margin: 0 4px;")
            self.lbl_snip.setStyleSheet("font-weight: bold; color: #a6adc8; font-size: 11px;")
            self.sep2.setStyleSheet("color: #45475a; margin: 0 4px;")
            self.lbl_tables.setStyleSheet("font-weight: bold; color: #a6adc8; font-size: 11px;")
        else:
            self.lbl_sym.setStyleSheet("font-weight: bold; color: #64748b; font-size: 11px;")
            self.sep.setStyleSheet("color: #cbd5e1; margin: 0 4px;")
            self.lbl_snip.setStyleSheet("font-weight: bold; color: #64748b; font-size: 11px;")
            self.sep2.setStyleSheet("color: #cbd5e1; margin: 0 4px;")
            self.lbl_tables.setStyleSheet("font-weight: bold; color: #64748b; font-size: 11px;")
        self.btn_close.set_dark_mode(is_dark)
