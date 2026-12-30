import sys
import urllib.parse
from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtGui import QAction, QKeySequence
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

APP_NAME = "PyTP Browser"
GOOGLE_SEARCH = "https://www.google.com/search?q="
QUICK_LINKS = [
    ("Google", "https://www.google.com/"),
    ("YouTube", "https://www.youtube.com/"),
    ("Wikipedia", "https://www.wikipedia.org/"),
    ("GitHub", "https://github.com/"),
]

NEW_TAB_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>New Tab</title>
<style>
  * { box-sizing: border-box; }
  body {
    margin: 0;
    min-height: 100vh;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    font-family: Segoe UI, Arial, sans-serif;
    background: #14161a;
    color: #e8eaed;
    padding: 24px;
  }
  .brand {
    font-size: 32px;
    font-weight: 700;
    letter-spacing: 0.5px;
    margin-bottom: 6px;
  }
  .tag {
    font-size: 13px;
    color: #9aa0a6;
    margin-bottom: 24px;
  }
  form {
    width: 100%;
    max-width: 540px;
    display: flex;
    gap: 8px;
    margin-bottom: 24px;
  }
  input {
    flex: 1;
    padding: 12px 16px;
    border-radius: 999px;
    border: 1px solid #3c4043;
    background: #202124;
    color: #e8eaed;
    font-size: 15px;
    outline: none;
  }
  input:focus {
    border-color: #8ab4f8;
  }
  button {
    padding: 12px 18px;
    border-radius: 999px;
    border: none;
    background: #8ab4f8;
    color: #14161a;
    font-weight: 600;
    cursor: pointer;
  }
  button:hover {
    filter: brightness(1.05);
  }
  .shortcuts {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    justify-content: center;
    max-width: 540px;
  }
  .chip {
    text-decoration: none;
    color: #e8eaed;
    background: #202124;
    border: 1px solid #3c4043;
    padding: 8px 14px;
    border-radius: 10px;
    font-size: 13px;
  }
  .chip:hover {
    border-color: #8ab4f8;
  }
</style>
</head>
<body>
  <div class="brand">PyTP Browser</div>
  <div class="tag">Lightweight PyQt6 + Chromium • Native New Tab</div>
  <form onsubmit="go(event)">
    <input id="q" type="text" placeholder="Search Google or enter a URL..." autofocus />
    <button type="submit">Go</button>
  </form>
  <div class="shortcuts">
    <a class="chip" href="https://www.google.com/">Google</a>
    <a class="chip" href="https://www.youtube.com/">YouTube</a>
    <a class="chip" href="https://www.wikipedia.org/">Wikipedia</a>
    <a class="chip" href="https://github.com/">GitHub</a>
  </div>
  <script>
    function go(e) {
      e.preventDefault();
      const raw = document.getElementById("q").value.trim();
      if (!raw) return;
      const lower = raw.toLowerCase();
      if (lower.startsWith("http://") || lower.startsWith("https://")) {
        window.location.href = raw;
      } else if (!raw.includes(" ") && raw.includes(".")) {
        window.location.href = "https://" + raw;
      } else {
        window.location.href = "https://www.google.com/search?q=" + encodeURIComponent(raw);
      }
    }
  </script>
</body>
</html>
"""


def to_url(raw: str) -> QUrl:
    text = raw.strip()
    if not text:
        return QUrl("about:blank")
    if text.startswith(("http://", "https://", "file://", "about:")):
        return QUrl(text)
    if " " in text or "." not in text:
        return QUrl(GOOGLE_SEARCH + urllib.parse.quote_plus(text))
    return QUrl("https://" + text)


class BrowserTab(QWidget):
    def __init__(self, on_state_change):
        super().__init__()
        self.on_state_change = on_state_change
        self.is_new_tab = True

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.view = QWebEngineView()
        self.view.urlChanged.connect(self._handle_url_changed)
        self.view.titleChanged.connect(self._handle_title_changed)
        layout.addWidget(self.view)

        self.show_new_tab()

    def show_new_tab(self):
        self.is_new_tab = True
        self.view.setHtml(NEW_TAB_HTML, QUrl("pytp://newtab"))
        self.on_state_change(self, "New Tab", "")

    def navigate(self, raw_text: str):
        cleaned = raw_text.strip()
        if not cleaned:
            self.show_new_tab()
            return
        self.is_new_tab = False
        self.view.setUrl(to_url(cleaned))

    def address_bar_text(self) -> str:
        if self.is_new_tab:
            return ""
        url_str = self.view.url().toString()
        return "" if url_str in ("", "about:blank", "pytp://newtab") else url_str

    def display_title(self) -> str:
        if self.is_new_tab:
            return "New Tab"
        return self.view.title().strip() or self.address_bar_text() or "New Tab"

    def _handle_url_changed(self, qurl: QUrl):
        url_str = qurl.toString()
        if url_str not in ("", "about:blank", "pytp://newtab"):
            self.is_new_tab = False
        self.on_state_change(self, self.display_title(), self.address_bar_text())

    def _handle_title_changed(self, _title: str):
        self.on_state_change(self, self.display_title(), self.address_bar_text())


class PyTPBrowser(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_NAME)
        self.resize(1200, 800)

        root = QWidget()
        self.setCentralWidget(root)
        main_layout = QVBoxLayout(root)
        main_layout.setContentsMargins(6, 6, 6, 6)
        main_layout.setSpacing(6)

        nav = QHBoxLayout()
        self.back_btn = QPushButton("←")
        self.fwd_btn = QPushButton("→")
        self.reload_btn = QPushButton("↻")
        self.new_tab_home_btn = QPushButton("New Tab")
        self.url_bar = QLineEdit()
        self.url_bar.setPlaceholderText("Search Google or enter URL...")
        self.go_btn = QPushButton("Go")
        self.add_tab_btn = QPushButton("+")

        for btn in (self.back_btn, self.fwd_btn, self.reload_btn, self.new_tab_home_btn):
            nav.addWidget(btn)
        nav.addWidget(self.url_bar, 1)
        nav.addWidget(self.go_btn)
        nav.addWidget(self.add_tab_btn)
        main_layout.addLayout(nav)

        shortcuts = QHBoxLayout()
        for label, url in QUICK_LINKS:
            chip = QPushButton(label)
            chip.clicked.connect(lambda _checked=False, target=url: self._open_in_current(target))
            shortcuts.addWidget(chip)
        shortcuts.addStretch(1)
        main_layout.addLayout(shortcuts)

        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.setMovable(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.tabs.currentChanged.connect(self._sync_active_tab)
        main_layout.addWidget(self.tabs)

        self.back_btn.clicked.connect(lambda: self._current().view.back())
        self.fwd_btn.clicked.connect(lambda: self._current().view.forward())
        self.reload_btn.clicked.connect(lambda: self._current().view.reload())
        self.new_tab_home_btn.clicked.connect(lambda: self._current().show_new_tab())
        self.url_bar.returnPressed.connect(self._submit_bar)
        self.go_btn.clicked.connect(self._submit_bar)
        self.add_tab_btn.clicked.connect(self.new_tab)

        self._setup_shortcuts()
        self.new_tab()

    def _setup_shortcuts(self):
        act_new_tab = QAction(self)
        act_new_tab.setShortcut(QKeySequence("Ctrl+T"))
        act_new_tab.triggered.connect(self.new_tab)
        self.addAction(act_new_tab)

        act_close_tab = QAction(self)
        act_close_tab.setShortcut(QKeySequence("Ctrl+W"))
        act_close_tab.triggered.connect(lambda: self.close_tab(self.tabs.currentIndex()))
        self.addAction(act_close_tab)

        act_focus_bar = QAction(self)
        act_focus_bar.setShortcut(QKeySequence("Ctrl+L"))
        act_focus_bar.triggered.connect(self._focus_address_bar)
        self.addAction(act_focus_bar)

    def _focus_address_bar(self):
        self.url_bar.setFocus(Qt.FocusReason.ShortcutFocusReason)
        self.url_bar.selectAll()

    def _current(self) -> BrowserTab:
        return self.tabs.currentWidget()

    def new_tab(self):
        tab = BrowserTab(self._on_tab_state_change)
        index = self.tabs.addTab(tab, "New Tab")
        self.tabs.setCurrentIndex(index)
        self._sync_active_tab()
        self._focus_address_bar()

    def close_tab(self, index: int):
        if index < 0:
            return
        if self.tabs.count() == 1:
            self._current().show_new_tab()
            return
        widget = self.tabs.widget(index)
        self.tabs.removeTab(index)
        widget.deleteLater()

    def _open_in_current(self, url: str):
        tab = self._current()
        if tab:
            tab.navigate(url)

    def _submit_bar(self):
        tab = self._current()
        if tab:
            tab.navigate(self.url_bar.text())

    def _on_tab_state_change(self, tab: BrowserTab, title: str, bar_text: str):
        idx = self.tabs.indexOf(tab)
        if idx != -1:
            trimmed = title if len(title) <= 22 else title[:19] + "..."
            self.tabs.setTabText(idx, trimmed)
        if tab is self._current():
            self.url_bar.setText(bar_text)
            self.setWindowTitle(f"{title} - {APP_NAME}")

    def _sync_active_tab(self):
        tab = self._current()
        if tab:
            self.url_bar.setText(tab.address_bar_text())
            self.setWindowTitle(f"{tab.display_title()} - {APP_NAME}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    window = PyTPBrowser()
    window.show()
    sys.exit(app.exec())