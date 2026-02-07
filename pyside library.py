# pyside_widget_catalog_single.py
from __future__ import annotations

import sys
from typing import Dict, Callable, Optional, Type, Union

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QDoubleValidator, QIntValidator, QKeyEvent
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QListWidget, QStackedWidget, QTextEdit,
    QSplitter, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit, QPlainTextEdit,
    QCheckBox, QRadioButton, QButtonGroup, QComboBox, QSpinBox, QSlider,
    QGroupBox, QFormLayout, QTableWidget, QTableWidgetItem,
    QTreeWidget, QTreeWidgetItem, QFileDialog, QMessageBox, QInputDialog, QColorDialog,
    QGraphicsView, QGraphicsScene, QTabWidget, QProgressBar, QFrame, QStyleFactory
)

APP_TITLE = "PySide6 Widget Catalog (single-file)"


# ---------------- Optional Matplotlib ----------------
def _maybe_enable_matplotlib() -> bool:
    try:
        import matplotlib  # noqa: F401
        from matplotlib.figure import Figure  # noqa: F401
        from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg  # noqa: F401
        return True
    except Exception:
        return False


HAS_MPL = _maybe_enable_matplotlib()


# ---------------- Reusable Components ----------------
class ScrollableWidget(QSplitter):
    """
    A simple vertical scroll-like container implemented with QSplitter? -> No.
    This is a placeholder docstring in case you want splitter-based. For scrolling, use QScrollArea.
    """

    # NOTE: kept for compatibility in case you had an older name.
    pass


from PySide6.QtWidgets import QScrollArea


class ScrollableWidget(QScrollArea):
    """A vertical scroll area container similar to Tkinter's ScrollableFrame.

    Usage:
        sw = ScrollableWidget()
        sw.add_label("Item")
    """

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.setWidgetResizable(True)

        self._content = QWidget()
        self._layout = QVBoxLayout(self._content)
        self._layout.setContentsMargins(8, 8, 8, 8)
        self._layout.setSpacing(6)
        self._layout.addStretch(1)

        self.setWidget(self._content)

    @property
    def content_widget(self) -> QWidget:
        return self._content

    @property
    def layout(self) -> QVBoxLayout:
        return self._layout

    def add_row(self, widget: QWidget) -> None:
        idx = max(0, self._layout.count() - 1)  # insert before stretch
        self._layout.insertWidget(idx, widget)

    def add_label(self, text: str) -> QLabel:
        w = QLabel(text)
        self.add_row(w)
        return w


class ValidatedLineEdit(QLineEdit):
    """Numeric QLineEdit with optional bounds (int/float).

    Parameters
    ----------
    value_type: int or float
    min_value / max_value: optional bounds
    allow_empty: if True, empty string is permitted (value() returns None)

    Signals
    -------
    valueChanged(object): emits parsed value (int/float/None) when valid
    """

    valueChanged = Signal(object)

    def __init__(
        self,
        value_type: Type[Union[int, float]] = float,
        min_value: Optional[Union[int, float]] = None,
        max_value: Optional[Union[int, float]] = None,
        *,
        allow_empty: bool = True,
        parent: Optional[QWidget] = None,
    ):
        super().__init__(parent)
        self._value_type = value_type
        self._min = min_value
        self._max = max_value
        self._allow_empty = allow_empty

        if value_type is int:
            v = QIntValidator(self)
            if min_value is not None:
                v.setBottom(int(min_value))
            if max_value is not None:
                v.setTop(int(max_value))
            self.setValidator(v)
        else:
            v = QDoubleValidator(self)
            if min_value is not None:
                v.setBottom(float(min_value))
            if max_value is not None:
                v.setTop(float(max_value))
            v.setNotation(QDoubleValidator.StandardNotation)
            v.setDecimals(6)
            self.setValidator(v)

        self.textChanged.connect(self._emit_if_valid)

    def value(self) -> Optional[Union[int, float]]:
        s = self.text().strip()
        if s == "":
            return None if self._allow_empty else None
        try:
            val = self._value_type(s)
        except Exception:
            return None
        if self._min is not None and val < self._min:
            return None
        if self._max is not None and val > self._max:
            return None
        return val

    def _emit_if_valid(self, _text: str) -> None:
        val = self.value()

        # if non-empty but invalid, don't emit
        if self.text().strip() != "" and self.hasAcceptableInput() is False:
            return

        # if empty and not allowed, don't emit
        if self.text().strip() == "" and not self._allow_empty:
            return

        self.valueChanged.emit(val)


# ---------------- Catalog App ----------------
class CatalogWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_TITLE)
        self.resize(1100, 700)

        QApplication.setStyle(QStyleFactory.create("Fusion"))

        self._pages: Dict[str, QWidget] = {}
        self._snippets: Dict[str, str] = {}

        self._build_ui()
        self._register_pages()
        self._set_page("Basic")

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        root = QHBoxLayout(central)
        root.setContentsMargins(8, 8, 8, 8)
        root.setSpacing(8)

        # Left nav
        left = QVBoxLayout()
        root.addLayout(left, 0)

        title = QLabel("Categories")
        title.setStyleSheet("font-weight: 700; font-size: 14px;")
        left.addWidget(title)

        self.nav = QListWidget()
        self.nav.setMinimumWidth(220)
        left.addWidget(self.nav, 1)

        btn_row = QHBoxLayout()
        left.addLayout(btn_row)
        self.btn_about = QPushButton("About")
        self.btn_quit = QPushButton("Quit")
        btn_row.addWidget(self.btn_about)
        btn_row.addStretch(1)
        btn_row.addWidget(self.btn_quit)

        self.btn_quit.clicked.connect(self.close)
        self.btn_about.clicked.connect(self._about)

        # Right: page + snippet
        self.split_v = QSplitter(Qt.Vertical)
        root.addWidget(self.split_v, 1)

        self.stack = QStackedWidget()
        self.split_v.addWidget(self.stack)

        snippet_frame = QGroupBox("Snippet (copy & paste)")
        snippet_layout = QVBoxLayout(snippet_frame)
        self.snippet = QTextEdit()
        self.snippet.setReadOnly(True)
        self.snippet.setLineWrapMode(QTextEdit.NoWrap)
        snippet_layout.addWidget(self.snippet)
        self.split_v.addWidget(snippet_frame)

        self.split_v.setStretchFactor(0, 3)
        self.split_v.setStretchFactor(1, 2)

        self.nav.currentRowChanged.connect(self._on_nav_changed)

    def _register_pages(self):
        self._add_page("Basic", self._page_basic, self._snippet_basic())
        self._add_page("Inputs", self._page_inputs, self._snippet_inputs())
        self._add_page("Lists_Tables", self._page_lists_tables, self._snippet_lists_tables())
        self._add_page("Layout", self._page_layout, self._snippet_layout())
        self._add_page("Dialogs", self._page_dialogs, self._snippet_dialogs())
        self._add_page("Canvas", self._page_canvas, self._snippet_canvas())
        self._add_page("Notebook", self._page_notebook, self._snippet_notebook())
        self._add_page("Progress", self._page_progress, self._snippet_progress())
        self._add_page("Events", self._page_events, self._snippet_events())
        self._add_page("Matplotlib", self._page_matplotlib, self._snippet_matplotlib())
        self._add_page("Components", self._page_components, self._snippet_components())

        for name in self._pages.keys():
            self.nav.addItem(name)

    def _add_page(self, name: str, builder: Callable[[], QWidget], snippet: str):
        w = builder()
        self._pages[name] = w
        self._snippets[name] = snippet
        self.stack.addWidget(w)

    def _on_nav_changed(self, row: int):
        if row < 0:
            return
        name = self.nav.item(row).text()
        self._set_page(name)

    def _set_page(self, name: str):
        self.stack.setCurrentWidget(self._pages[name])
        self.snippet.setPlainText(self._snippets.get(name, ""))

    def _about(self):
        QMessageBox.information(
            self,
            "About",
            "PySide6 Widget Catalog (single-file)\n"
            "- Choose a category on the left\n"
            "- Demos on the top, snippets on the bottom\n"
            "- Matplotlib is optional\n\n"
            "Reusable components included:\n"
            "  • ScrollableWidget (vertical scroll container)\n"
            "  • ValidatedLineEdit (numeric QLineEdit)\n",
        )

    # ---------------- Snippets ----------------
    def _snippet_basic(self) -> str:
        return (
            "# Label / Button / LineEdit / Text\n"
            "label = QLabel('Title')\n"
            "btn = QPushButton('Run')\n"
            "edit = QLineEdit()\n"
            "log = QPlainTextEdit()\n"
        )

    def _snippet_inputs(self) -> str:
        return (
            "# CheckBox / RadioButton / ComboBox / SpinBox / Slider\n"
            "chk = QCheckBox('Enable')\n"
            "rb1 = QRadioButton('A'); rb2 = QRadioButton('B')\n"
            "cb = QComboBox(); cb.addItems(['item 1','item 2'])\n"
            "sp = QSpinBox(); sp.setRange(0, 100)\n"
            "sl = QSlider(Qt.Horizontal); sl.setRange(0, 100)\n"
        )

    def _snippet_lists_tables(self) -> str:
        return (
            "# QListWidget / QTableWidget / QTreeWidget\n"
            "lw = QListWidget()\n"
            "tbl = QTableWidget(rows, cols)\n"
            "tree = QTreeWidget(); tree.setHeaderLabels(['A','B'])\n"
        )

    def _snippet_layout(self) -> str:
        return (
            "# QSplitter (like PanedWindow)\n"
            "sp = QSplitter(Qt.Horizontal)\n"
            "sp.addWidget(left_widget)\n"
            "sp.addWidget(right_widget)\n"
        )

    def _snippet_dialogs(self) -> str:
        return (
            "# QFileDialog / QMessageBox / QInputDialog / QColorDialog\n"
            "path, _ = QFileDialog.getOpenFileName(self, 'Open')\n"
            "QMessageBox.information(self, 'Done', 'OK')\n"
            "text, ok = QInputDialog.getText(self, 'Input', 'Name?')\n"
            "color = QColorDialog.getColor()\n"
        )

    def _snippet_canvas(self) -> str:
        return (
            "# QGraphicsView / QGraphicsScene\n"
            "scene = QGraphicsScene()\n"
            "scene.addRect(10,10,100,60)\n"
            "view = QGraphicsView(scene)\n"
        )

    def _snippet_notebook(self) -> str:
        return (
            "# QTabWidget\n"
            "tabs = QTabWidget()\n"
            "tabs.addTab(tab1, 'Tab1')\n"
            "tabs.addTab(tab2, 'Tab2')\n"
        )

    def _snippet_progress(self) -> str:
        return (
            "# QProgressBar\n"
            "pb = QProgressBar()\n"
            "pb.setRange(0, 100)\n"
            "pb.setValue(30)\n"
        )

    def _snippet_events(self) -> str:
        return (
            "# mousePressEvent / keyPressEvent\n"
            "def mousePressEvent(self, e):\n"
            "    print(e.position())\n"
            "def keyPressEvent(self, e):\n"
            "    print(e.key())\n"
        )

    def _snippet_matplotlib(self) -> str:
        return (
            "# Matplotlib embed (optional)\n"
            "from matplotlib.figure import Figure\n"
            "from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg\n"
            "fig = Figure(figsize=(5,3))\n"
            "canvas = FigureCanvasQTAgg(fig)\n"
        )

    def _snippet_components(self) -> str:
        return (
            "# ScrollableWidget\n"
            "sw = ScrollableWidget()\n"
            "sw.add_label('Item')\n\n"
            "# ValidatedLineEdit\n"
            "ve = ValidatedLineEdit(float, min_value=0.0, max_value=100.0)\n"
            "ve.setText('12.3')\n"
            "value = ve.value()  # float or None\n"
        )

    # ---------------- Page helpers ----------------
    def _wrap(self, title: str) -> QGroupBox:
        box = QGroupBox(title)
        lay = QVBoxLayout(box)
        lay.setContentsMargins(10, 10, 10, 10)
        lay.setSpacing(8)
        return box

    # ---------------- Pages ----------------
    def _page_basic(self) -> QWidget:
        box = self._wrap("Basic widgets")
        lay = box.layout()

        lay.addWidget(QLabel("Label"))
        lay.addWidget(QLabel("サンプルタイトル"))

        row = QHBoxLayout()
        row.addWidget(QLabel("LineEdit (EditBox):"))
        e = QLineEdit()
        e.setText("123.4")
        e.setMaximumWidth(260)
        row.addWidget(e)
        row.addStretch(1)
        lay.addLayout(row)

        lay.addWidget(QLabel("Text (log):"))
        log = QPlainTextEdit()
        log.setPlainText("ログ表示例\n- line1\n- line2\n")
        lay.addWidget(log, 1)

        def run():
            from datetime import datetime
            log.appendPlainText(f"[{datetime.now().strftime('%H:%M:%S')}] Button clicked")

        btn = QPushButton("Button")
        btn.clicked.connect(run)
        lay.addWidget(btn)

        return box

    def _page_inputs(self) -> QWidget:
        box = self._wrap("Inputs / selections")
        lay = box.layout()

        chk = QCheckBox("CheckBox")
        chk.setChecked(True)
        lay.addWidget(chk)

        rb_a = QRadioButton("Radio A")
        rb_b = QRadioButton("Radio B")
        group = QButtonGroup(box)
        group.addButton(rb_a)
        group.addButton(rb_b)
        rb_a.setChecked(True)
        lay.addWidget(rb_a)
        lay.addWidget(rb_b)

        form = QFormLayout()
        cb = QComboBox()
        cb.addItems(["ZrO2", "HfO2", "HZO"])
        form.addRow("ComboBox", cb)

        sp = QSpinBox()
        sp.setRange(0, 100)
        form.addRow("SpinBox", sp)

        sl = QSlider(Qt.Horizontal)
        sl.setRange(0, 100)
        form.addRow("Slider", sl)

        lay.addLayout(form)
        lay.addStretch(1)
        return box

    def _page_lists_tables(self) -> QWidget:
        box = self._wrap("Lists / tables")
        lay = box.layout()

        split = QSplitter(Qt.Horizontal)

        gb1 = QGroupBox("QListWidget")
        l1 = QVBoxLayout(gb1)
        lw = QListWidget()
        for i in range(1, 21):
            lw.addItem(f"item {i}")
        l1.addWidget(lw)

        gb2 = QGroupBox("QTreeWidget / QTableWidget")
        l2 = QVBoxLayout(gb2)

        tree = QTreeWidget()
        tree.setHeaderLabels(["A", "B", "C"])
        for r in range(1, 16):
            item = QTreeWidgetItem([str(r), str(r * 10), f"row{r}"])
            tree.addTopLevelItem(item)
        l2.addWidget(tree, 1)

        tbl = QTableWidget(8, 3)
        tbl.setHorizontalHeaderLabels(["Col A", "Col B", "Col C"])
        for r in range(8):
            for c in range(3):
                tbl.setItem(r, c, QTableWidgetItem(f"{r},{c}"))
        l2.addWidget(tbl, 1)

        split.addWidget(gb1)
        split.addWidget(gb2)
        split.setStretchFactor(0, 1)
        split.setStretchFactor(1, 2)

        lay.addWidget(split, 1)
        return box

    def _page_layout(self) -> QWidget:
        box = self._wrap("Layout widgets")
        lay = box.layout()

        sp = QSplitter(Qt.Horizontal)

        left = QGroupBox("Left pane")
        ll = QVBoxLayout(left)
        ll.addWidget(QLabel("Frame/GroupBox example"))
        ll.addWidget(QPushButton("Button"))
        ll.addStretch(1)

        right = QGroupBox("Right pane")
        rl = QVBoxLayout(right)
        rl.addWidget(QLabel("The right pane is wider."))
        rl.addWidget(QLineEdit())
        rl.addStretch(1)

        sp.addWidget(left)
        sp.addWidget(right)
        sp.setStretchFactor(0, 1)
        sp.setStretchFactor(1, 2)

        lay.addWidget(sp, 1)
        return box

    def _page_dialogs(self) -> QWidget:
        box = self._wrap("Dialogs")
        lay = box.layout()

        def open_file():
            path, _ = QFileDialog.getOpenFileName(self, "Open file")
            if path:
                QMessageBox.information(self, "Selected", path)

        def ask_name():
            text, ok = QInputDialog.getText(self, "Input", "名前を入力してください")
            if ok:
                QMessageBox.information(self, "Result", f"入力: {text}")

        def pick_color():
            color = QColorDialog.getColor(parent=self)
            if color.isValid():
                QMessageBox.information(self, "Color", color.name())

        lay.addWidget(QPushButton("QFileDialog.getOpenFileName()", clicked=open_file))
        lay.addWidget(QPushButton("QInputDialog.getText()", clicked=ask_name))
        lay.addWidget(QPushButton("QColorDialog.getColor()", clicked=pick_color))
        lay.addWidget(QPushButton("QMessageBox.information()", clicked=lambda: QMessageBox.information(self, "Info", "Hello")))
        lay.addStretch(1)
        return box

    def _page_canvas(self) -> QWidget:
        box = self._wrap("Canvas (QGraphicsView)")
        lay = box.layout()

        scene = QGraphicsScene()
        scene.addRect(30, 30, 190, 110)
        scene.addText("Graphics rect").setPos(75, 75)
        scene.addEllipse(270, 40, 200, 200)
        scene.addText("Ellipse").setPos(345, 140)

        view = QGraphicsView(scene)
        lay.addWidget(view, 1)
        return box

    def _page_notebook(self) -> QWidget:
        box = self._wrap("Notebook (QTabWidget)")
        lay = box.layout()

        tabs = QTabWidget()

        tab1 = QWidget()
        t1 = QVBoxLayout(tab1)
        t1.addWidget(QLabel("Tab A contents"))
        t1.addWidget(QLineEdit())
        t1.addStretch(1)

        tab2 = QWidget()
        t2 = QVBoxLayout(tab2)
        t2.addWidget(QLabel("Tab B contents"))
        t2.addWidget(QPushButton("Action"))
        t2.addStretch(1)

        tabs.addTab(tab1, "Tab A")
        tabs.addTab(tab2, "Tab B")

        lay.addWidget(tabs, 1)
        return box

    def _page_progress(self) -> QWidget:
        box = self._wrap("Progressbar")
        lay = box.layout()

        pb = QProgressBar()
        pb.setRange(0, 100)
        pb.setValue(0)

        row = QHBoxLayout()
        btn_step = QPushButton("Step +10")
        btn_reset = QPushButton("Reset")
        row.addWidget(btn_step)
        row.addWidget(btn_reset)
        row.addStretch(1)

        def step():
            pb.setValue(min(100, pb.value() + 10))

        def reset():
            pb.setValue(0)

        btn_step.clicked.connect(step)
        btn_reset.clicked.connect(reset)

        lay.addWidget(pb)
        lay.addLayout(row)
        lay.addStretch(1)
        return box

    def _page_events(self) -> QWidget:
        box = self._wrap("Events / key + mouse")
        lay = box.layout()

        info = QLabel("クリック位置とキー入力を表示します。\n(フォーカスを当てるために下の枠をクリックしてください)")
        lay.addWidget(info)

        log = QPlainTextEdit()
        log.setReadOnly(True)
        lay.addWidget(log, 1)

        class ClickArea(QFrame):
            def __init__(self):
                super().__init__()
                self.setFrameShape(QFrame.StyledPanel)
                self.setMinimumHeight(130)
                self.setFocusPolicy(Qt.StrongFocus)

            def mousePressEvent(self, e):
                p = e.position()
                log.appendPlainText(f"Click: x={p.x():.0f}, y={p.y():.0f}")
                self.setFocus()

            def keyPressEvent(self, e: QKeyEvent):
                log.appendPlainText(f"Key: {e.text()!r} (key={e.key()})")

        lay.addWidget(QLabel("Click area:"))
        area = ClickArea()
        lay.addWidget(area)

        return box

    def _page_matplotlib(self) -> QWidget:
        box = self._wrap("Matplotlib embed (optional)")
        lay = box.layout()

        if not HAS_MPL:
            lay.addWidget(QLabel("matplotlib is not installed. Run: pip install matplotlib"))
            lay.addStretch(1)
            return box

        from matplotlib.figure import Figure
        from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg

        fig = Figure(figsize=(5, 3))
        ax = fig.add_subplot(111)
        ax.plot([1, 2, 3, 4], [1, 4, 2, 3])
        ax.set_title("Matplotlib in PySide6")

        canvas = FigureCanvasQTAgg(fig)
        lay.addWidget(canvas, 1)
        return box

    def _page_components(self) -> QWidget:
        box = self._wrap("Reusable components (copy into your projects)")
        lay = box.layout()

        sp = QSplitter(Qt.Horizontal)

        left = QGroupBox("ScrollableWidget (vertical)")
        ll = QVBoxLayout(left)
        sw = ScrollableWidget()
        for i in range(1, 51):
            sw.add_label(f"Parameter {i:02d}")
        ll.addWidget(sw)

        right = QGroupBox("ValidatedLineEdit (numeric)")
        rl = QVBoxLayout(right)

        form = QFormLayout()
        ve_float = ValidatedLineEdit(float, min_value=0.0, max_value=100.0)
        ve_float.setText("12.3")
        form.addRow("float (0.0–100.0)", ve_float)

        ve_int = ValidatedLineEdit(int, min_value=1, max_value=10)
        ve_int.setText("5")
        form.addRow("int (1–10)", ve_int)

        rl.addLayout(form)

        out = QLabel("value: -")
        rl.addWidget(out)

        def refresh(_=None):
            out.setText(f"value: float={ve_float.value()} / int={ve_int.value()}")

        ve_float.valueChanged.connect(refresh)
        ve_int.valueChanged.connect(refresh)

        btn = QPushButton("Read values")
        btn.clicked.connect(refresh)
        rl.addWidget(btn)
        rl.addStretch(1)

        sp.addWidget(left)
        sp.addWidget(right)
        sp.setStretchFactor(0, 2)
        sp.setStretchFactor(1, 1)

        lay.addWidget(sp, 1)
        return box


def main() -> int:
    app = QApplication(sys.argv)
    w = CatalogWindow()
    w.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
