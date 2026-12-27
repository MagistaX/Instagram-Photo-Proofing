# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Focus Proof contributors
import sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PySide6.QtCore import *
from PySide6.QtGui import *
from PySide6.QtWidgets import *
import engine as e

STYLE = """
QWidget {background:#292929;color:#e2e2e2;font:13px "Segoe UI","Open Sans",sans-serif}
QPushButton,QComboBox {border:1px solid #484848;background:#343434;border-radius:3px;padding:5px 9px;min-height:17px}
QComboBox {background:#202020;padding-left:9px}
QComboBox::drop-down {border:none;width:20px}
QAbstractItemView {background:#292929;selection-background-color:#535353;selection-color:white;outline:none}
QPushButton:hover,QComboBox:hover {background:#414141;border-color:#707070}
QPushButton:checked {background:#505050;color:white;border-color:#6b6b6b}
QPushButton#primary {background:#e2b478;color:#201e1a;font-weight:600;padding:8px}
QPushButton:disabled,QPushButton#primary:disabled {background:#303030;color:#888;border-color:#404040}
QLabel#caption {color:#fafafa;font-weight:600;border-top:1px solid #444;padding-top:9px}
QLabel#hint {color:#b5b5b5;font-size:12px}
QLabel#value {color:#ebc38c;font:12px Consolas,monospace}
QLabel#legend {color:#e8e8e8;font-size:12px}
QSlider::groove:horizontal {height:2px;background:#151515}
QSlider::sub-page:horizontal {background:#999}
QSlider::handle:horizontal {background:#ddd;width:7px;margin:-5px 0;border-radius:1px}
QSlider::handle:horizontal:hover {background:#e2b478}
QSlider {min-height:21px}
QScrollArea {border:0}
QScrollBar:vertical {width:7px;background:#292929}
QScrollBar::handle:vertical {background:#575757;min-height:25px}
QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical {height:0}
QToolTip {background:#eee;color:#222;padding:4px}
"""


def label(title, kind=""):
    w = QLabel(title)
    w.setObjectName(kind)
    return w


def button(name, func):
    w = QPushButton(name)
    w.clicked.connect(func)
    return w


def row(parent):
    r = QHBoxLayout()
    r.setSpacing(6)
    parent.addLayout(r)
    return r


class Select(QComboBox):
    def paintEvent(self, event):
        super().paintEvent(event)
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.translate(self.width() - 15, self.height() / 2)
        p.setPen(QPen(QColor("#bcbcbc"), 1.4))
        p.drawPolyline(QPolygonF([QPointF(-4, -2), QPointF(0, 2), QPointF(4, -2)]))


class Viewer(QWidget):
    def __init__(self):
        super().__init__()
        self.setMinimumSize(360, 270)
        self.setMouseTracking(True)
        self.images = []
        self.mode = 1
        self.split = 0.5
        self.reset()

    def reset(self, one=False):
        self.zoom = 1 / self.devicePixelRatioF() if one else 0
        self.pan = QPointF()
        self.update()

    def geometryForView(self):
        w, h = self.width(), self.height()
        pane = w / 2 if self.mode == 0 else w
        im = self.images[0]
        z = self.zoom or min((pane - 20) / im.width(), (h - 24) / im.height())
        return pane, h, z

    def paintEvent(self, event):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor("#181818"))
        p.setPen(QColor("#aaaaaa"))
        if not self.images:
            c = self.rect().center()
            p.translate(c)
            p.setRenderHint(QPainter.Antialiasing)
            p.setPen(QPen(QColor("#888"), 1.5))
            p.drawRoundedRect(QRectF(-23, -55, 46, 34), 2, 2)
            p.drawEllipse(QPointF(11, -45), 3, 3)
            p.drawPolyline(
                QPolygonF(
                    [
                        QPointF(-22, -29),
                        QPointF(-10, -41),
                        QPointF(2, -29),
                        QPointF(10, -35),
                        QPointF(22, -24),
                    ]
                )
            )
            f = p.font()
            f.setPixelSize(17)
            p.setFont(f)
            p.setPen(QColor("#dedede"))
            p.drawText(
                QRect(-190, -3, 380, 26),
                Qt.AlignCenter,
                "Drop a photo or click to open",
            )
            f.setPixelSize(12)
            p.setFont(f)
            p.setPen(QColor("#999"))
            p.drawText(
                QRect(-190, 26, 380, 22),
                Qt.AlignCenter,
                "JPEG    /    PNG    /    TIFF    /    WebP",
            )
            return
        w, h, z = self.geometryForView()
        p.setRenderHint(
            QPainter.SmoothPixmapTransform, z * self.devicePixelRatioF() < 1
        )
        v = self.mode == 1
        cut = round(self.split * (w if v else h))
        for i, im in enumerate(self.images):
            p.save()
            if self.mode == 0:
                p.setClipRect(QRectF(w * i, 0, w, h))
                p.translate(w * i, 0)
            elif v:
                p.setClipRect(QRectF(cut if i else 0, 0, w - cut if i else cut, h))
            else:
                p.setClipRect(QRectF(0, cut if i else 0, w, h - cut if i else cut))
            p.drawImage(
                QRectF(
                    (w - im.width() * z) / 2 + self.pan.x(),
                    (h - im.height() * z) / 2 + self.pan.y(),
                    im.width() * z,
                    im.height() * z,
                ),
                im,
            )
            p.restore()
        p.setPen(QPen(QColor("#f2f2f2" if self.mode else "#666666"), 1))
        if self.mode:
            dot = QPointF(cut, h / 2) if v else QPointF(w / 2, cut)
            if v:
                p.drawLine(cut, 0, cut, int(h))
            else:
                p.drawLine(0, cut, int(w), cut)
            p.setRenderHint(QPainter.Antialiasing)
            p.setBrush(QColor("#252525"))
            p.drawEllipse(dot, 12, 12)
            p.drawText(
                QRectF(dot.x() - 12, dot.y() - 12, 24, 24),
                Qt.AlignCenter,
                "↔" if v else "↕",
            )
        else:
            p.drawLine(int(w), 0, int(w), int(h))
        p.setPen(QColor("#eee"))
        p.fillRect(8, 8, 64, 23, QColor(16, 18, 22, 210))
        p.drawText(
            QRect(8, 8, 64, 23), Qt.AlignCenter, f"{z * self.devicePixelRatioF():.0%}"
        )

    def coord(self, pos):
        return pos.x() if self.mode == 1 else pos.y()

    def near(self, pos):
        return (
            self.mode
            and abs(
                self.coord(pos)
                - self.coord(QPointF(self.width(), self.height())) * self.split
            )
            < 13
        )

    def mousePressEvent(self, ev):
        if not self.images and ev.button() == Qt.LeftButton:
            self.window().openFile(0)
            return
        self.last = ev.position()
        self.drag = self.near(self.last) and ev.button() == Qt.LeftButton

    def mouseMoveEvent(self, ev):
        pos = ev.position()
        if ev.buttons() and self.images and hasattr(self, "last"):
            if self.drag:
                self.split = max(
                    0.01,
                    min(
                        0.99,
                        self.coord(pos)
                        / (self.width() if self.mode == 1 else self.height()),
                    ),
                )
            else:
                self.pan += pos - self.last
            self.last = pos
            self.update()
        else:
            self.setCursor(
                (Qt.SplitHCursor if self.mode == 1 else Qt.SplitVCursor)
                if self.near(pos)
                else Qt.OpenHandCursor
            )

    def wheelEvent(self, ev):
        if not self.images:
            return
        w, h, z = self.geometryForView()
        pos = ev.position()
        anchor = QPointF(pos.x() % w - w / 2, pos.y() - h / 2)
        self.zoom = min(10, max(0.04, z * 1.2 ** (ev.angleDelta().y() / 120)))
        self.pan = anchor - (anchor - self.pan) * (self.zoom / z)
        self.update()

    def mouseDoubleClickEvent(self, ev):
        self.reset(not self.zoom)


class Window(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setMinimumWidth(930)
        self.setWindowTitle("Focus Proof 0.3   /   Instagram export studio")
        self.resize(1260, 800)
        self.setAcceptDrops(True)
        self.src = self.ref = self.job = self.data = None
        self.paths = [None, None]
        self.pool = ThreadPoolExecutor(1)
        self.rev = 0
        self.waiting = False
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.start)
        self.poll = QTimer(self)
        self.poll.timeout.connect(self.finish)
        self.poll.start(35)
        root = QWidget()
        self.setCentralWidget(root)
        layout = QHBoxLayout(root)
        layout.setContentsMargins(12, 10, 10, 10)
        main = QVBoxLayout()
        layout.addLayout(main, 1)
        bar = row(main)
        bar.addWidget(button("Open…", lambda: self.openFile(0)))
        bar.addWidget(button("IG copy…", lambda: self.openFile(1)))
        bar.addStretch()
        self.group = QButtonGroup(self)
        for i, name in enumerate(["Side by side", "Vertical", "Horizontal"]):
            b = QPushButton(name)
            b.setCheckable(True)
            self.group.addButton(b, i)
            bar.addWidget(b)
            b.setChecked(i == 1)
        self.group.idClicked.connect(self.viewMode)
        bar.addStretch()
        self.view = Viewer()
        bar.addWidget(button("Fit", lambda: self.view.reset()))
        bar.addWidget(button("100%", lambda: self.view.reset(True)))
        self.legend = label("", "legend")
        self.legend.setAlignment(Qt.AlignCenter)
        self.legend.setFixedHeight(20)
        main.addWidget(self.legend)
        main.addWidget(self.view, 1)
        self.info = label(
            "Ctrl + O   Open photo       /       Wheel   Zoom       /       Drag   Pan or move divider",
            "hint",
        )
        self.info.setWordWrap(True)
        main.addWidget(self.info)
        side = QVBoxLayout()
        layout.addLayout(side)
        area = QScrollArea()
        area.setWidgetResizable(True)
        area.setFixedWidth(329)
        side.addWidget(area)
        inner = QWidget()
        area.setWidget(inner)
        panel = QVBoxLayout(inner)
        panel.setSpacing(6)
        panel.setContentsMargins(12, 3, 6, 6)

        def section(t):
            panel.addSpacing(5)
            panel.addWidget(label(t, "caption"))

        def combo(items, idx=0):
            c = Select()
            c.addItems(list(items))
            c.setCurrentIndex(idx)
            panel.addWidget(c)
            c.currentIndexChanged.connect(self.change)
            return c

        def slider(t, value, lo=0, hi=100):
            box = QWidget()
            r = QHBoxLayout(box)
            r.setContentsMargins(0, 1, 0, 1)
            title = label(t)
            title.setFixedWidth(108)
            r.addWidget(title)
            n = label(str(value), "value")
            n.setFixedWidth(30)
            n.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            s = QSlider(Qt.Horizontal)
            s.setRange(lo, hi)
            s.setValue(value)
            s.setAccessibleName(t)
            s.valueChanged.connect(lambda v: n.setText(str(v)))
            s.valueChanged.connect(self.change)
            r.addWidget(s, 1)
            r.addWidget(n)
            panel.addWidget(box)
            return s

        title = label("Compare")
        title.setStyleSheet("font-size:16px;font-weight:600;padding-bottom:3px")
        panel.addWidget(title)
        self.mode = combo(
            [
                "Resized vs Export",
                "Export vs JPEG simulation",
                "Export vs IG copy",
                "Export vs matched JPEG",
                "Source vs IG copy",
                "Export vs Spectrum",
                "Source vs Spectrum",
            ],
            5,
        )
        self.description = label("", "hint")
        self.description.setWordWrap(True)
        panel.addWidget(self.description)
        self.reference = label("", "hint")
        self.reference.setWordWrap(True)
        panel.addWidget(self.reference)
        self.sim = slider("JPEG quality", 80, 30, 100)
        self.specBox = QWidget()
        panel.addWidget(self.specBox)
        outer = panel
        panel = QVBoxLayout(self.specBox)
        panel.setContentsMargins(0, 0, 0, 0)
        section("Spectrum JPEG")
        self.profile = combo(e.PROFILES)
        self.sampling = combo(
            ["4:4:4    Full color resolution", "4:2:0    Subsample color"]
        )
        self.sq = slider("Quality", 75, 10, 95)
        self.exportBox = QWidget()
        outer.addWidget(self.exportBox)
        panel = QVBoxLayout(self.exportBox)
        panel.setContentsMargins(0, 0, 0, 0)
        section("Crop and resize")
        self.size = combo(e.SIZES)
        self.method = combo(e.FILTERS)
        self.x = slider("Horizontal", 50)
        self.y = slider("Vertical", 50)
        self.warning = label("", "hint")
        self.warning.setWordWrap(True)
        panel.addWidget(self.warning)
        section("Sharpening")
        r = row(panel)
        for name, values in [
            ("Off", (0, 0, 90)),
            ("Portrait", (48, 16, 90)),
            ("Detail", (80, 26, 75)),
        ]:
            r.addWidget(button(name, lambda _, v=values: self.preset(v)))
        self.fine = slider("Fine detail", 48, 0, 150)
        self.mid = slider("Mid detail", 16)
        self.halo = slider("Halo protection", 90)
        section("JPEG export    /    sRGB")
        self.q = slider("Quality", 95, 65, 100)
        outer.addStretch()
        self.save = button("Export JPEG…", self.export)
        self.save.setObjectName("primary")
        side.addWidget(self.save)
        QShortcut(QKeySequence.Open, self, activated=lambda: self.openFile(0))
        QShortcut(QKeySequence.Save, self, activated=self.export)
        self.change()

    def viewMode(self, i):
        self.view.mode = i
        self.view.reset()

    def preset(self, v):
        for s, n in zip((self.fine, self.mid, self.halo), v):
            s.setValue(n)

    def dragEnterEvent(self, ev):
        if ev.mimeData().hasUrls():
            ev.acceptProposedAction()

    def dropEvent(self, ev):
        for i, u in enumerate(ev.mimeData().urls()[:2]):
            if u.isLocalFile():
                self.openFile(i, u.toLocalFile())

    def openFile(self, i, path=None):
        if not path:
            path = QFileDialog.getOpenFileName(
                self,
                "Open Instagram copy" if i else "Open source photo",
                "",
                "Photos (*.jpg *.jpeg *.png *.webp *.tif *.tiff);;All files (*)",
            )[0]
        if not path:
            return
        try:
            img = e.read(path)
        except Exception as ex:
            QMessageBox.warning(self, "Cannot open photo", str(ex))
            return
        self.paths[i] = Path(path).resolve()
        if i:
            self.ref = img
            note = (
                "No compatible JPEG tables"
                if not img[1]
                else "JPEG tables  •  "
                + ["4:4:4", "4:2:2", "4:2:0"][img[1]["subsampling"]]
            )
            self.reference.setText(
                f"{Path(path).name}  •  {img[0].width} × {img[0].height}\n{note}"
            )
            self.mode.setCurrentIndex(2)
        else:
            self.src = img[0]
            self.view.images = []
            self.view.reset()
            self.setWindowTitle(
                f"Focus Proof 0.3   /   {Path(path).name}   •   {self.src.width} × {self.src.height}"
            )
            self.x.setValue(50)
            self.y.setValue(50)
            if self.mode.currentIndex() in (2, 4):
                self.mode.setCurrentIndex(5)
        self.change()

    def change(self, *_):
        self.rev += 1
        self.data = None
        self.save.setEnabled(False)
        m = self.mode.currentIndex()
        self.mode.model().item(4).setEnabled(self.ref is not None)
        self.mode.model().item(2).setEnabled(self.ref is not None)
        self.mode.model().item(3).setEnabled(bool(self.ref and self.ref[1]))
        self.sim.parentWidget().setVisible(m == 1)
        self.specBox.setVisible(m in (5, 6))
        self.exportBox.setVisible(m not in (4, 6))
        self.reference.setVisible(m in (2, 3, 4))
        self.save.setText("Save Spectrum JPEG…" if m == 6 else "Export JPEG…")
        self.save.setVisible(m != 4)
        self.description.setText(
            [
                "Check sharpening and JPEG encoding against the resized image.",
                "Local JPEG estimate using 4:2:0 sampling.",
                "Compare your export with the loaded Instagram file.",
                "Use the reference JPEG tables and sampling for a local estimate.",
                "Compare the source with the loaded Instagram file.",
                "Recompress the export with the Spectrum client encoder.",
                "Encode the full source at its original size. Crop, sharpening and export quality are bypassed.",
            ][m]
        )
        h = e.SIZES[self.size.currentText()]
        diff = (
            self.src.width * h - self.src.height * 1080 if self.src is not None else 0
        )
        self.x.parentWidget().setVisible(bool(h and diff > 0))
        self.y.parentWidget().setVisible(bool(h and diff < 0))
        self.warning.setVisible(not h)
        warn = (
            self.src is not None
            and not 0.75 <= self.src.width / self.src.height <= 1080 / 566
        )
        self.warning.setText(
            "Full frame, no padding. Instagram may crop this aspect ratio."
            if warn
            else "Full frame, no padding or upscaling."
        )
        if m != getattr(self, "previous", None):
            self.view.reset()
            self.previous = m
        if self.src is None:
            return
        self.legend.setText("Updating preview…")
        self.info.setText("Processing…")
        self.timer.start(300 if m == 6 else 115)

    def start(self):
        if self.job:
            self.waiting = True
            return
        self.waiting = False
        vals = (
            [self.size.currentText(), self.method.currentText()]
            + [
                s.value()
                for s in [self.x, self.y, self.fine, self.mid, self.halo, self.q]
            ]
            + [
                self.mode.currentIndex(),
                self.sq.value()
                if self.mode.currentIndex() in (5, 6)
                else self.sim.value(),
                self.profile.currentText(),
                self.sampling.currentIndex(),
            ]
        )
        self.job = (self.rev, self.pool.submit(e.render, self.src, self.ref, vals))

    def finish(self):
        if not self.job or not self.job[1].done():
            return
        rev, future = self.job
        self.job = None
        if rev == self.rev:
            try:
                a, b, data, note = future.result()
                if self.view.images and self.view.images[0].size() != QSize(*a.size):
                    self.view.reset()
                self.view.images = [
                    QImage(
                        i.tobytes(),
                        i.width,
                        i.height,
                        3 * i.width,
                        QImage.Format_RGB888,
                    ).copy()
                    for i in [a, b]
                ]
                self.view.update()
                m = self.mode.currentIndex()
                left, right = [
                    ("Resized", "Export"),
                    ("Export", "JPEG simulation"),
                    ("Export", "IG copy"),
                    ("Export", "Matched JPEG"),
                    ("Source", "IG copy"),
                    ("Export", "Spectrum"),
                    ("Source", "Spectrum"),
                ][m]
                self.legend.setText(
                    f"A    {left}                 /                 B    {right}"
                )
                if m == 4:
                    summary = note or "Reference at native resolution"
                elif m == 6:
                    summary = note
                else:
                    summary = (
                        f"Export  {len(data) / 1024:.0f} KB     sRGB  4:4:4    {note}"
                    )
                self.info.setText(f"{a.width} × {a.height} px      /      " + summary)
                self.data = data
                self.save.setEnabled(data is not None)
            except Exception as ex:
                self.view.images = []
                self.view.update()
                self.legend.setText("Preview unavailable")
                self.info.setText(str(ex))
        if self.waiting and not self.timer.isActive():
            self.start()

    def export(self):
        if not self.data:
            return
        path = QFileDialog.getSaveFileName(
            self,
            "Export JPEG",
            str(
                self.paths[0].with_name(
                    self.paths[0].stem
                    + ("_Spectrum.jpg" if self.mode.currentIndex() == 6 else "_IG.jpg")
                )
            ),
            "JPEG (*.jpg *.jpeg)",
        )[0]
        if not path:
            return
        if not path.lower().endswith((".jpg", ".jpeg")):
            path += ".jpg"
            if (
                Path(path).exists()
                and QMessageBox.question(self, "Overwrite?", path) != QMessageBox.Yes
            ):
                return
        if Path(path).resolve() in self.paths:
            QMessageBox.warning(self, "Protected input", "Choose a different name.")
            return
        f = QSaveFile(path)
        if (
            not f.open(QIODevice.WriteOnly)
            or f.write(self.data) != len(self.data)
            or not f.commit()
        ):
            QMessageBox.warning(self, "Failed to save", f.errorString())
            return
        self.info.setText("Saved   •   " + Path(path).name)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(STYLE)
    win = Window()
    win.show()
    sys.exit(app.exec())
