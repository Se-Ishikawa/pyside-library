# pyside library
A practical, single-file PySide6 widget catalog and UI component library for building real-world desktop applications.  
This repository provides a runnable widget catalog with reusable components and copy-ready code snippets, intended for engineers developing internal tools, engineering utilities, and desktop GUIs.

---
## Overview
This project provides a **single-file PySide6 widget catalog** implemented in Python.  
It is designed as a practical reference for building desktop applications, demonstrating commonly used PySide6 widgets in runnable form and offering reusable UI components that are frequently required in real-world projects.

---
## Included files
### `pyside library.py`
Core script containing:
- Runnable widget catalog application
- Reusable UI components
- Copy-ready code snippets
- Optional Matplotlib embedding (graceful fallback if not installed)

This single file is intended to be copied, modified, or embedded directly into engineering tools and internal applications.

---
## Included components
### Reusable components (Custom)
#### `ScrollableWidget`
A vertically scrollable container implemented using `QScrollArea`.
- Automatic resizing of inner content
- Suitable for long forms, parameter lists, and settings panels
- Simple API (`add_label`, `add_row`) for rapid UI construction

#### `ValidatedLineEdit`
A numeric `QLineEdit` with live validation.
- Supports `int` and `float`
- Optional minimum and maximum value constraints
- Prevents invalid input at typing time
- Emits parsed numeric values via signal
- Suitable for engineering parameters such as temperature, pressure, time, or voltage

---
## Standard widgets (Catalog)
The following PySide6 widgets are demonstrated in runnable form.
### Basic
- `QLabel`
- `QPushButton`
- `QLineEdit`
- `QPlainTextEdit`

### Inputs
- `QCheckBox`
- `QRadioButton`
- `QComboBox`
- `QSpinBox`
- `QSlider`

### Lists & Tables
- `QListWidget`
- `QTreeWidget`
- `QTableWidget`

### Layout
- `QVBoxLayout`
- `QHBoxLayout`
- `QGroupBox`
- `QSplitter`

### Dialogs
- `QMessageBox`
- `QFileDialog`
- `QInputDialog`
- `QColorDialog`

### Canvas
- `QGraphicsView`
- `QGraphicsScene`
- Basic drawing primitives (rectangle, ellipse, text)

### Notebook
- `QTabWidget` (tabbed UI)

### Progress
- `QProgressBar` (determinate)

### Events
- Mouse events
- Keyboard events
- Focus handling

### Matplotlib (Optional)
- Embedded Matplotlib figure (`FigureCanvasQTAgg`)
- Runs even if `matplotlib` is not installed (graceful fallback)

---
## Typical use cases
- Rapid prototyping of desktop GUI applications
- Development of internal tools and engineering utilities
- Reference implementation for commonly used PySide6 widgets
- Migration reference from Tkinter / ttk to PySide6
- Base template for in-house UI standards

---
## Limitations and notes
- This project is intended as a **UI reference and component library**, not as a GUI builder.
- It does not provide automated layout generation or drag-and-drop UI design.
- Code snippets are provided as reference and starting points, not as a framework.

---
## Requirements
- PySide6
