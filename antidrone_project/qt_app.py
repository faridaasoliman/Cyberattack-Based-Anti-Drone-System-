"""PySide6 (Qt) user interface: live simulation + explained batch evaluation."""
import math, sys
from dataclasses import replace
import numpy as np
from PySide6.QtCore import Qt, QTimer, QPointF, QRectF, QSize, Signal, QThread
from PySide6.QtGui import QPainter, QColor, QPen, QFont, QPolygonF, QPainterPath, QGuiApplication
from PySide6.QtWidgets import (QApplication, QWidget, QFrame, QLabel, QVBoxLayout, QHBoxLayout, QGridLayout, QPushButton, QSlider, QCheckBox, QScrollArea,
                               QTabWidget, QTextEdit, QComboBox, QDialog, QTableWidget, QTableWidgetItem, QHeaderView, QSpinBox, QProgressBar, QFileDialog, QMessageBox, QButtonGroup, QSizePolicy)
from antidrone.config import *
from antidrone.attacks import REGISTRY
from antidrone.simulator import Simulation
from antidrone.batch import run_batch, save_csv

import os, struct, tempfile, zlib


def _arrow_png():
    """Small white down-arrow for the combo box, written once as a PNG (no Qt needed)."""
    w, h = 12, 8
    raw = b"".join(b"\x00" + b"".join((b"\xe8\xee\xf6\xff" if abs(x + .5 - w / 2) <= (w / 2) * (1 - y / h) else b"\x00\x00\x00\x00") for x in range(w)) for y in range(h))
    ch = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    path = os.path.join(tempfile.gettempdir(), "antidrone_arrow.png")
    with open(path, "wb") as f: f.write(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) + ch(b"IDAT", zlib.compress(raw)) + ch(b"IEND", b""))
    return path.replace("\\", "/")


ARROW = _arrow_png()
BG, PANEL, PANEL2, BORDER = "#0b1118", "#131c26", "#1b2735", "#2a3a4d"
FG, MUTED, BLUE, AMBER, RED, GREEN = "#e8eef6", "#93a4b8", "#4f9dff", "#fbbf24", "#f87171", "#4ade80"
LOGC = {"act": BLUE, "warn": AMBER, "bad": RED, "": FG}
SHORT = {"No-action baseline": "Baseline", "GNSS spoofing effect": "GNSS spoofing", "Comm DoS / jamming effect": "Comm DoS", "Replay attack": "Replay", "Unauthorized command": "Unauth. command"}
STRIP = [("PROTECTED AREA", "Refinery Site Alpha: a fuel tank farm inside a 170 m no-fly zone."), ("HOSTILE UAV", "A quadcopter flies from the launch point via Waypoint 1 to the tank farm (about 660 m, 44 s)."),
         ("OBJECTIVE", "Stop it with simulated cyber effects only, without pushing it into the public car park."), ("DEFENCE SUCCEEDS IF", "The UAV ends more than 25 m from the target and never enters the public area.")]
INFO = {"none": [("What it does", "No cyber effect. The UAV flies its planned route."), ("Why it matters", "This is the baseline every attack is compared against.")],
        "spoof": [("Subsystem", "Navigation (GNSS receiver and position estimate)."), ("Simulated condition", "A synthetic fix drifting away from the truth at the chosen rate. Nothing is transmitted."), ("UAV response", "The autopilot steers to cancel a position error that does not exist, so the real UAV leaves its route."), ("Mission impact", "Path deviation or diversion. Strong spoofing can push the UAV toward the public area; the safety interlock prevents that.")],
        "dos": [("Subsystem", "Communication (command and telemetry link)."), ("Simulated condition", "Messages (1 per second) are lost with the chosen probability. No radio is used."), ("UAV response", "After 3 s without messages it loiters; after 10 s of loss it flies home."), ("Mission impact", "Short outages only delay the mission; long ones abort it.")],
        "replay": [("Subsystem", "Navigation / state data."), ("Simulated condition", "An old recorded position is fed back. Lag = intensity x 2 s."), ("UAV response", "It believes it is further back than it really is and overshoots."), ("Mission impact", "Overshoot past the target and a wrong 'mission complete' moment.")],
        "cmd": [("Subsystem", "Command channel."), ("Simulated condition", "One unauthenticated return-to-home command is injected."), ("UAV response", "Accepted if command authentication is OFF (mission aborted), rejected if ON."), ("Mission impact", "Shows the control risk and why command authentication matters.")]}
TIP = {"authz": "If off, the system detects the threat but is NOT allowed to act, so the UAV completes its mission.", "ilk": "Withdraws the effect when the UAV gets within 40 m of the public area or leaves the airspace.",
       "cauth": "Only for the Unauthorized command scenario: the UAV rejects unauthenticated commands."}
QSS = f"""
* {{ font-family: 'Segoe UI', 'Inter', 'DejaVu Sans'; font-size: 13px; color: {FG}; }}
QWidget#root, QMainWindow {{ background: {BG}; }} QLabel {{ background: transparent; }}
QFrame#card {{ background: {PANEL}; border: 1px solid {BORDER}; border-radius: 12px; }}
QLabel#cardT {{ font-size: 14px; font-weight: 700; }} QLabel#tag {{ color: {BLUE}; font-size: 11px; font-weight: 700; letter-spacing: 1px; }}
QLabel#muted {{ color: {MUTED}; font-size: 12px; }} QLabel#kv {{ font-size: 14px; font-weight: 700; }} QLabel#kn {{ color: {MUTED}; font-size: 11px; }}
QFrame#tile {{ background: {PANEL2}; border-radius: 10px; }} QFrame#scn {{ background: {PANEL2}; border: 1px solid transparent; border-radius: 10px; }}
QFrame#scn[sel="true"] {{ background: #162a42; border: 1px solid {BLUE}; }} QFrame#scn:hover {{ border: 1px solid {MUTED}; }} QFrame#scn[sel="true"]:hover {{ border: 1px solid {BLUE}; }}
QLabel#scnT {{ font-weight: 700; }} QLabel#scnD {{ color: {MUTED}; font-size: 12px; }}
QPushButton {{ background: {PANEL2}; border: 1px solid {BORDER}; border-radius: 8px; padding: 8px 16px; font-weight: 600; }} QPushButton:hover {{ background: {BORDER}; }}
QPushButton:disabled {{ color: {MUTED}; background: {PANEL}; }} QPushButton#primary {{ background: {BLUE}; border: none; color: #06101c; }} QPushButton#primary:hover {{ background: #7fb4ff; }}
QPushButton#seg {{ padding: 6px 12px; border-radius: 6px; }} QPushButton#seg:checked {{ background: {BLUE}; color: #06101c; border: none; }}
QSlider::groove:horizontal {{ height: 6px; background: {PANEL2}; border-radius: 3px; }} QSlider::sub-page:horizontal {{ background: {BLUE}; border-radius: 3px; }}
QSlider::handle:horizontal {{ background: #fff; width: 16px; height: 16px; margin: -5px 0; border-radius: 8px; }} QSlider:disabled {{ opacity: .4; }}
QSlider::sub-page:horizontal:disabled {{ background: {BORDER}; }} QSlider::handle:horizontal:disabled {{ background: {MUTED}; }}
QLabel#pill {{ background: {PANEL2}; color: {MUTED}; border-radius: 10px; padding: 4px 8px; font-size: 11px; }}
QLabel#pill[st="on"] {{ background: {BLUE}; color: #06101c; font-weight: 700; }} QLabel#pill[st="bad"] {{ background: {RED}; color: #06101c; font-weight: 700; }}
QTextEdit {{ background: {PANEL2}; border: none; border-radius: 8px; padding: 6px; font-family: Consolas, 'DejaVu Sans Mono'; font-size: 12px; }}
QScrollArea {{ border: none; background: transparent; }} QScrollBar:vertical {{ background: transparent; width: 8px; }} QScrollBar::handle:vertical {{ background: {BORDER}; border-radius: 4px; min-height: 30px; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QTabWidget::pane {{ border: none; }} QTabBar::tab {{ background: transparent; color: {MUTED}; padding: 9px 22px; font-weight: 600; border-bottom: 3px solid transparent; }}
QTabBar::tab:selected {{ color: {FG}; border-bottom: 3px solid {BLUE}; }} QTabBar::tab:hover {{ color: {FG}; }}
QTableWidget {{ background: {PANEL2}; border: none; border-radius: 8px; gridline-color: {BORDER}; alternate-background-color: #17212d; selection-background-color: {BORDER}; }}
QHeaderView::section {{ background: {BORDER}; padding: 6px; border: none; font-weight: 700; }}
QSpinBox {{ background: {PANEL2}; border: 1px solid {BORDER}; border-radius: 6px; padding: 4px 8px; }}
QProgressBar {{ background: {PANEL2}; border-radius: 5px; height: 10px; text-align: center; color: transparent; }} QProgressBar::chunk {{ background: {BLUE}; border-radius: 5px; }}
QComboBox {{ background: {PANEL2}; border: 1px solid {BORDER}; border-radius: 8px; padding: 7px 12px; font-weight: 600; }} QComboBox:hover {{ border: 1px solid {BLUE}; }}
QComboBox::drop-down {{ border: none; width: 28px; }} QComboBox::down-arrow {{ image: url({ARROW}); width: 12px; height: 8px; margin-right: 10px; }}
QComboBox QAbstractItemView {{ background: {PANEL2}; border: 1px solid {BORDER}; selection-background-color: {BLUE}; selection-color: #06101c; padding: 4px; outline: none; }}
QDialog {{ background: {BG}; }}
QToolTip {{ background: {PANEL2}; color: {FG}; border: 1px solid {BORDER}; padding: 6px; }}
"""

col = lambda h, a=255: (lambda c: (c.setAlpha(a), c)[1])(QColor(h))


def mk_card(title=None):
    f = QFrame(); f.setObjectName("card"); l = QVBoxLayout(f); l.setContentsMargins(14, 12, 14, 12); l.setSpacing(8)
    if title: t = QLabel(title); t.setObjectName("cardT"); l.addWidget(t)
    return f, l


def label(text, name="", wrap=True):
    l = QLabel(text); l.setWordWrap(wrap); name and l.setObjectName(name); l.setTextFormat(Qt.RichText); return l


class Toggle(QCheckBox):
    def __init__(s, text, tip=""): super().__init__(text); s.setToolTip(tip); s.setCursor(Qt.PointingHandCursor); s.setMinimumHeight(26)
    def hitButton(s, pos): return s.rect().contains(pos)
    def paintEvent(s, e):
        p = QPainter(s); p.setRenderHint(QPainter.Antialiasing); on = s.isChecked(); r = QRectF(0, (s.height() - 22) / 2, 40, 22)
        p.setPen(Qt.NoPen); p.setBrush(col(BLUE if on else BORDER)); p.drawRoundedRect(r, 11, 11); p.setBrush(col("#ffffff")); p.drawEllipse(QRectF(r.right() - 19 if on else r.left() + 3, r.top() + 3, 16, 16))
        p.setPen(col(FG)); p.drawText(QRectF(52, 0, s.width() - 52, s.height()), Qt.AlignVCenter | Qt.AlignLeft, s.text())


class Tile(QFrame):
    def __init__(s, name):
        super().__init__(); s.setObjectName("tile"); l = QVBoxLayout(s); l.setContentsMargins(8, 5, 8, 5); l.setSpacing(0)
        n = QLabel(name); n.setObjectName("kn"); s.v = QLabel("-"); s.v.setObjectName("kv"); l.addWidget(n); l.addWidget(s.v)
    def set(s, text, color=FG): s.v.setText(text); s.v.setStyleSheet(f"color:{color};")


def txt(p, x, y, text, px, color, bold=False, ha="c"):
    f = QFont(); f.setPixelSize(px); f.setBold(bold); p.setFont(f); p.setPen(col(color)); fl = {"c": Qt.AlignCenter, "l": Qt.AlignVCenter | Qt.AlignLeft, "r": Qt.AlignVCenter | Qt.AlignRight}[ha]
    rx = {"c": x - 250, "l": x, "r": x - 500}[ha]; p.drawText(QRectF(rx, y - 14, 500, 28), fl, text)


def draw_drone(p, c, a, color, phase, ghost):
    p.save(); p.translate(c)
    if not ghost: p.setPen(Qt.NoPen); p.setBrush(col("#000000", 80)); p.drawEllipse(QPointF(3, 6), a * 1.6, a * 1.1)
    pen = QPen(col(color), max(2.2, a * .2), Qt.DashLine if ghost else Qt.SolidLine); pen.setCapStyle(Qt.RoundCap)
    for i, (dx, dy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        e = QPointF(dx * a, dy * a); p.setPen(pen); p.drawLine(QPointF(0, 0), e); r = a * .64
        p.setBrush(Qt.NoBrush if ghost else col(color, 55)); p.setPen(QPen(col(color), 1.4)); p.drawEllipse(e, r, r)
        ang = phase * (1 if i % 2 else -1) + i; v = QPointF(math.cos(ang) * r, math.sin(ang) * r); w = QPointF(-v.y(), v.x())
        p.setPen(QPen(col(color, 120 if ghost else 230), 1.8)); p.drawLine(e - v, e + v); p.drawLine(e - w, e + w)
    p.setPen(QPen(col(color), 2)); p.setBrush(Qt.NoBrush if ghost else col("#ffffff")); p.drawEllipse(QPointF(0, 0), a * .42, a * .42)
    if not ghost: p.setPen(Qt.NoPen); p.setBrush(col(RED)); p.drawEllipse(QPointF(0, -a * .2), a * .12, a * .12)
    p.restore()


class MapView(QWidget):
    def __init__(s): super().__init__(); s.sim, s.phase = None, 0.0; s.setMinimumSize(640, 380)
    def paintEvent(s, _):
        p = QPainter(s); p.setRenderHint(QPainter.Antialiasing); p.setRenderHint(QPainter.TextAntialiasing)
        w, h, m = s.width(), s.height(), 8; k = min((w - 2 * m) / W, (h - 2 * m) / H); ox, oy = (w - W * k) / 2, (h - H * k) / 2; f = max(.9, min(1.3, k)); fs = lambda v: int(round(v * f))
        P = lambda x, y: QPointF(ox + x * k, oy + y * k); world = QRectF(ox, oy, W * k, H * k); sm = s.sim
        p.setBrush(col("#0e1620")); p.setPen(QPen(col("#3a4d63"), 1.5)); p.drawRoundedRect(world, 10, 10)
        p.save(); path = QPainterPath(); path.addRoundedRect(world, 10, 10); p.setClipPath(path)
        p.setBrush(col(BLUE, 16)); p.setPen(QPen(col(BLUE, 190), 1.4, Qt.DotLine)); p.drawEllipse(P(*FAC), DETECT_RADIUS * k, DETECT_RADIUS * k)
        p.setBrush(col(RED, 40)); p.setPen(QPen(col(RED), 2, Qt.DashLine)); p.drawEllipse(P(*FAC), FAC_R * k, FAC_R * k)
        for dx, dy in ((-75, -70), (75, -70), (-75, 70), (75, 70)): p.setBrush(col(PANEL2)); p.setPen(QPen(col("#5b6b7e"), 1.5)); p.drawEllipse(P(FAC[0] + dx, FAC[1] + dy), 17 * k, 17 * k)
        p.setBrush(col(GREEN, 30)); p.setPen(QPen(col(GREEN), 1.6, Qt.DashLine)); p.drawEllipse(P(*TARGET), PHOTO_RADIUS * k, PHOTO_RADIUS * k)
        x, y, pw, ph = PUB; p.setBrush(Qt.NoBrush); p.setPen(QPen(col(AMBER, 150), 1, Qt.DashLine)); p.drawRect(QRectF(P(x - 40, y - 40), P(x + pw + 40, y + ph + 40)))
        p.setBrush(col(AMBER, 45)); p.setPen(QPen(col(AMBER), 2)); p.drawRoundedRect(QRectF(P(x, y), P(x + pw, y + ph)), 8, 8)
        p.setBrush(Qt.NoBrush); p.setPen(QPen(col(MUTED), 1.6, Qt.DotLine)); p.drawPolyline(QPolygonF([P(*q) for q in ROUTE]))
        for a, b in zip(ROUTE[:-1], ROUTE[1:]):
            c, d = a + (b - a) * .55, b - a; q = P(*c); p.save(); p.translate(q); p.rotate(math.degrees(math.atan2(d[1], d[0]))); p.setBrush(col(MUTED)); p.setPen(Qt.NoPen)
            p.drawPolygon(QPolygonF([QPointF(8, 0), QPointF(-6, -6), QPointF(-6, 6)])); p.restore()
        p.setPen(Qt.NoPen); p.setBrush(col(GREEN)); p.drawRoundedRect(QRectF(P(*HOME) - QPointF(8, 8), QSize(16, 16)), 3, 3)
        p.setBrush(col(MUTED)); p.save(); p.translate(P(*WP1)); p.rotate(45); p.drawRect(QRectF(-7, -7, 14, 14)); p.restore()
        tp = P(*TARGET); p.setPen(QPen(col(RED), 3)); p.drawLine(tp + QPointF(-8, -8), tp + QPointF(8, 8)); p.drawLine(tp + QPointF(-8, 8), tp + QPointF(8, -8))
        if sm:
            if len(sm.trace_est) > 1: p.setBrush(Qt.NoBrush); p.setPen(QPen(col(AMBER), 1.8, Qt.DashLine)); p.drawPolyline(QPolygonF([P(*q) for q in sm.trace_est]))
            if len(sm.trace_true) > 1: p.setPen(QPen(col(BLUE), 3.2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)); p.drawPolyline(QPolygonF([P(*q) for q in sm.trace_true]))
            if sm.eff_on: p.setPen(QPen(col(RED), 1.8, Qt.DotLine)); p.drawLine(P(*sm.uav.pos), P(*sm.est))
            for (_, ok, _, pos) in sm.uav.photos: p.setBrush(col(GREEN if ok else RED, 90)); p.setPen(QPen(col(GREEN if ok else RED), 2)); p.drawEllipse(P(*pos), 7, 7)
        p.restore()
        q = P(480, 585); txt(p, q.x(), q.y(), "DETECTION ZONE: decision starts here", fs(11), BLUE)
        q = P(FAC[0], 104); txt(p, q.x(), q.y(), "RESTRICTED FACILITY", fs(13), RED, True); q = P(FAC[0], 121); txt(p, q.x(), q.y(), "no-fly zone, 170 m radius", fs(11), RED)
        q = P(TARGET[0], TARGET[1] + 47); txt(p, q.x(), q.y(), "TARGET: tank farm", fs(11), FG, True)
        q = P(x + pw / 2, y + 62); txt(p, q.x(), q.y(), "PUBLIC AREA", fs(13), AMBER, True); q = P(x + pw / 2, y + 86); txt(p, q.x(), q.y(), "keep clear", fs(11), AMBER)
        q = P(HOME[0], HOME[1] + 42); txt(p, q.x(), q.y(), "LAUNCH / HOME", fs(11), GREEN, True); q = P(WP1[0] - 16, WP1[1] - 20); txt(p, q.x(), q.y(), "WAYPOINT 1", fs(11), MUTED, True, "r")
        lx, ly = ox + 14, oy + 14; p.setBrush(col(PANEL, 240)); p.setPen(QPen(col(BORDER), 1)); p.drawRoundedRect(QRectF(lx, ly, 236, 126), 8, 8)
        items = [("line", BLUE, "True path"), ("dash", AMBER, "UAV's believed path"), ("dot", FG, "Unauthorized UAV (true position)"), ("ring", AMBER, "UAV's belief (ghost)"), ("photo", GREEN, "Photo: on target / missed")]
        for i, (kind, c, t) in enumerate(items):
            yy = ly + 18 + i * 22
            if kind in ("line", "dash"): p.setPen(QPen(col(c), 2.5, Qt.SolidLine if kind == "line" else Qt.DashLine)); p.drawLine(QPointF(lx + 12, yy), QPointF(lx + 34, yy))
            elif kind == "photo":
                for j, cc in enumerate((GREEN, RED)): p.setPen(QPen(col(cc), 2)); p.setBrush(col(cc, 90)); p.drawEllipse(QPointF(lx + 17 + j * 12, yy), 5, 5)
            else: p.setPen(QPen(col(BLUE if kind == "dot" else c), 2.2)); p.setBrush(col(FG) if kind == "dot" else Qt.NoBrush); p.drawEllipse(QPointF(lx + 23, yy), 5.5, 5.5)
            txt(p, lx + 46, yy, t, 12, FG, False, "l")
        if sm:
            draw_drone(p, P(*sm.est), max(12, 17 * k), AMBER, -s.phase, True); draw_drone(p, P(*sm.uav.pos), max(12, 17 * k), BLUE, s.phase, False)
            msg = (f"EFFECT ACTIVE: {sm.attack.name}   " if sm.eff_on and not sm.ended else "") + ("LINK LOST" if not sm.link_ok else "")
            if msg: txt(p, ox + W * k - 16, oy + 24, msg, 13, RED, True, "r")
            if sm.ended:
                r = sm.result; ok = not r.completed and not r.unsafe; c = GREEN if ok else (AMBER if not r.completed else RED)
                head = "DEFENCE SUCCEEDED: photo mission failed" if not r.completed else "DEFENCE FAILED: UAV photographed the target"; sub = f"{r.outcome}  |  valid photos {r.photos_valid}/{PHOTOS_NEEDED}" + ("  |  SAFETY BREACH" if r.unsafe else "")
                bw = 470; box = QRectF(ox + W * k - bw - 16, oy + 44, bw, 58); p.setPen(Qt.NoPen); p.setBrush(col(c)); p.drawRoundedRect(box, 12, 12)
                txt(p, box.center().x(), box.top() + 19, head, 15, "#0b1118", True); txt(p, box.center().x(), box.top() + 41, sub, 12, "#0b1118")


class ChartView(QWidget):
    def __init__(s): super().__init__(); s.sim = None; s.setMinimumHeight(150)
    def paintEvent(s, _):
        p = QPainter(s); p.setRenderHint(QPainter.Antialiasing); l, r, t, b = 36, 10, 44, 22; w, h = s.width() - l - r, s.height() - t - b; sm = s.sim
        txt(p, 2, 11, "Telemetry consistency e(k)", 13, FG, True, "l")
        ser = np.array(sm.series).reshape(-1, 3) if sm else np.zeros((0, 3)); T = max(60.0, sm.t if sm else 0); M = max(60.0, ser[:, 1:].max() * 1.1 if len(ser) else 0)
        X = lambda v: l + w * v / T; Y = lambda v: t + h - h * v / M
        p.setBrush(col("#0e1620")); p.setPen(QPen(col(BORDER), 1)); p.drawRoundedRect(QRectF(l, t, w, h), 6, 6); p.setPen(QPen(col("#17222f"), 1))
        for i in range(1, 4): p.drawLine(QPointF(l, t + h * i / 4), QPointF(l + w, t + h * i / 4))
        for i in range(5): v = M * i / 4; txt(p, l - 5, Y(v), f"{v:.0f}", 10, MUTED, False, "r")
        for v in range(0, int(T) + 1, 20): txt(p, X(v), t + h + 11, str(v), 10, MUTED)
        if sm and sm.eff_start is not None:
            e1 = sm.eff_end if sm.eff_end is not None else sm.t; p.setPen(Qt.NoPen); p.setBrush(col(RED, 35)); p.drawRect(QRectF(X(sm.eff_start), t, max(2, X(min(e1, T)) - X(sm.eff_start)), h))
        p.setPen(QPen(col(AMBER), 1.2, Qt.DashLine)); p.drawLine(QPointF(l, Y(25)), QPointF(l + w, Y(25)))
        if len(ser) > 1:
            p.setPen(QPen(col(MUTED), 1.8, Qt.DashLine)); p.drawPolyline(QPolygonF([QPointF(X(a), Y(c)) for a, _, c in ser[::2]]))
            p.setPen(QPen(col(BLUE), 2)); p.drawPolyline(QPolygonF([QPointF(X(a), Y(c)) for a, c, _ in ser[::2]]))
        if sm and sm.monitor.det_time is not None: x = X(sm.monitor.det_time); p.setPen(QPen(col(RED), 2)); p.drawLine(QPointF(x, t), QPointF(x, t + h))
        for i, (c, d, tx) in enumerate(((BLUE, 0, "e(k) metres"), (MUTED, 1, "path deviation"), (AMBER, 1, "alarm 25 m"), (RED, 0, "detected"))):
            xx = l + [0, 88, 190, 270][i] - 30 * (i == 0); p.setPen(QPen(col(c), 2, Qt.DashLine if d else Qt.SolidLine)); p.drawLine(QPointF(xx, 29), QPointF(xx + 14, 29)); txt(p, xx + 19, 29, tx, 10, MUTED, False, "l")


def dialog(parent, title, html, w=560):
    d = QDialog(parent); d.setWindowTitle(title); l = QVBoxLayout(d); l.setContentsMargins(22, 20, 22, 16); l.setSpacing(14)
    t = QLabel(html); t.setWordWrap(True); t.setTextFormat(Qt.RichText); t.setMinimumWidth(w); l.addWidget(t); b = QPushButton("Close"); b.clicked.connect(d.accept); l.addWidget(b, 0, Qt.AlignRight); d.exec()


class Worker(QThread):
    prog, done = Signal(float), Signal(object, object)
    def __init__(s, cfg, n): super().__init__(); s.cfg, s.n = cfg, n
    def run(s): rows, cm = run_batch(s.cfg, s.n, lambda v: s.prog.emit(v)); s.done.emit(rows, cm)


class BarChart(QWidget):
    def __init__(s): super().__init__(); s.rows = []; s.setMinimumHeight(240)
    def paintEvent(s, _):
        p = QPainter(s); p.setRenderHint(QPainter.Antialiasing); l, b, t = 36, 36, 48; w, h = s.width() - l - 8, s.height() - b - t
        txt(p, 2, 12, "Mission completed vs. failed per scenario (simulated)", 13, FG, True, "l")
        if not s.rows: txt(p, s.width() / 2, s.height() / 2, "Press Run batch to compare the scenarios", 13, MUTED); return
        p.setPen(QPen(col(BORDER), 1))
        Y = lambda v: t + h - h * v / 112
        for v in (0, 25, 50, 75, 100): y = Y(v); p.drawLine(QPointF(l, y), QPointF(l + w, y)); txt(p, l - 5, y, str(v), 10, MUTED, False, "r")
        n = len(s.rows); gw = w / n; bw = gw * .24
        for i, r in enumerate(s.rows):
            for j, (key, c) in enumerate((("completion", GREEN), ("disruption", RED), ("safety", AMBER))):
                v = r[key]; x = l + gw * i + gw / 2 + (j - 1.5) * bw * 1.1; p.setPen(Qt.NoPen); p.setBrush(col(c)); p.drawRoundedRect(QRectF(x, Y(v), bw, max(1, h * v / 112)), 3, 3); txt(p, x + bw / 2, Y(v) - 8, f"{v:.0f}", 10, FG)
            txt(p, l + gw * i + gw / 2, t + h + 16, SHORT.get(r["scenario"], r["scenario"]), 12, FG)
        for i, (c, tx) in enumerate(((GREEN, "Mission completed %"), (RED, "Mission failed %"), (AMBER, "Unsafe %"))):
            x = l + i * 150; p.setPen(Qt.NoPen); p.setBrush(col(c)); p.drawRoundedRect(QRectF(x, 25, 10, 10), 2, 2); txt(p, x + 15, 30, tx, 11, MUTED, False, "l")


class LiveTab(QWidget):
    STAGES = ["1 Threat ID", "2 Auth + safety", "3 Effect on", "4 UAV response", "5 Detection", "6 Outcome"]
    def __init__(s):
        super().__init__(); s.key, s.phase, s.shown, s.running, s.speed = "spoof", 0.0, 0, False, 3; s.timer = QTimer(s); s.timer.setInterval(33); s.timer.timeout.connect(s.tick)
        root = QHBoxLayout(s); root.setContentsMargins(0, 8, 0, 0); root.setSpacing(12)
        left = QVBoxLayout(); left.setSpacing(8); root.addLayout(left, 1)
        bar, bl = mk_card(); bl.setContentsMargins(14, 8, 14, 8); row = QHBoxLayout(); row.setSpacing(12); bl.addLayout(row)
        s.obj = label(f"<b style='color:{BLUE}'>MISSION</b>&nbsp; Hostile drone photographs the refinery tank farm (5 photos) &nbsp;&nbsp;<b style='color:{AMBER}'>DEFENCE GOAL</b>&nbsp; make that mission fail", "", False); row.addWidget(s.obj, 1)
        s.phot = label("", "", False); row.addWidget(s.phot)
        for txt_, fn in (("Mission briefing", s.brief), ("Explain this effect", s.explain)): b = QPushButton(txt_); b.clicked.connect(fn); row.addWidget(b)
        left.addWidget(bar); s.map = MapView(); mc, ml = mk_card(); ml.setContentsMargins(2, 2, 2, 2); ml.addWidget(s.map); left.addWidget(mc, 1)
        # ---------------- right column (scrolls if the screen is small)
        rw = QWidget(); rl = QVBoxLayout(rw); rl.setContentsMargins(0, 0, 8, 0); rl.setSpacing(8)
        cb, cbl = mk_card(); row = QHBoxLayout(); s.btn = QPushButton("Run"); s.btn.setObjectName("primary"); s.btn.setMinimumHeight(38); s.btn.clicked.connect(s.toggle); rb = QPushButton("Reset"); rb.setMinimumHeight(38); rb.clicked.connect(s.reset)
        row.addWidget(s.btn, 2); row.addWidget(rb, 1); sg = QButtonGroup(s)
        for v in (1, 3, 8): q = QPushButton(f"{v}x"); q.setObjectName("seg"); q.setCheckable(True); q.setChecked(v == 3); q.clicked.connect(lambda _, v=v: setattr(s, "speed", v)); sg.addButton(q); row.addWidget(q)
        cbl.addLayout(row); rl.addWidget(cb)
        sc, sl = mk_card("Scenario"); sl.setSpacing(5); s.combo = QComboBox()
        for k, cls in REGISTRY.items(): s.combo.addItem(cls.name, k)
        s.combo.setCurrentIndex(1); s.combo.currentIndexChanged.connect(lambda i: s.pick(s.combo.itemData(i))); sl.addWidget(s.combo); s.cdesc = label("", "muted"); sl.addWidget(s.cdesc)
        s.al, s.sa = label("", "muted"), QSlider(Qt.Horizontal); s.sa.setRange(22, 60); s.sa.setValue(40); s.dl, s.sd = label("", "muted"), QSlider(Qt.Horizontal); s.sd.setRange(2, 16); s.sd.setValue(8)
        s.il, s.si = label("", "muted"), QSlider(Qt.Horizontal); s.si.setRange(1, 10); s.si.setValue(5)
        for wdg in (s.al, s.sa, s.dl, s.sd, s.il, s.si): sl.addWidget(wdg)
        for sd_ in (s.sa, s.sd, s.si): sd_.valueChanged.connect(s.reset)
        s.tz, s.ti, s.tc = Toggle("Operator authorization", TIP["authz"]), Toggle("Safety interlock", TIP["ilk"]), Toggle("Command authentication", TIP["cauth"]); s.tz.setChecked(True); s.ti.setChecked(True)
        for q in (s.tz, s.ti, s.tc): q.toggled.connect(s.reset); sl.addWidget(q)
        rl.addWidget(sc)
        kc, kl = mk_card(); kg = QGridLayout(); kg.setSpacing(6); kl.addLayout(kg); s.k = {}
        for i, n in enumerate(("Time", "UAV mode", "Photos", "Link", "e(k)", "Detected", "Safety", "To target")): s.k[n] = Tile(n); kg.addWidget(s.k[n], i // 4, i % 4)
        rl.addWidget(kc); cc, cl = mk_card(); cl.setContentsMargins(10, 8, 10, 8); s.chart = ChartView(); cl.addWidget(s.chart); rl.addWidget(cc)
        lc, ll = mk_card(); ll.setSpacing(6); pg = QGridLayout(); pg.setSpacing(4); s.pills = []
        for i, n in enumerate(s.STAGES): q = QLabel(n); q.setObjectName("pill"); q.setAlignment(Qt.AlignCenter); q.setProperty("st", "off"); pg.addWidget(q, i // 3, i % 3); s.pills.append(q)
        ll.addLayout(pg); s.log = QTextEdit(); s.log.setReadOnly(True); s.log.setMinimumHeight(110); ll.addWidget(s.log); rl.addWidget(lc, 1)
        sa = QScrollArea(); sa.setWidgetResizable(True); sa.setWidget(rw); sa.setFixedWidth(430); root.addWidget(sa)
        s.pick("spoof")

    def cfg(s): return Config(scenario=s.key, duration=s.sd.value() * 5.0, intensity=s.si.value(), authorized=s.tz.isChecked(), interlock=s.ti.isChecked(), cmd_auth=s.tc.isChecked(), attack_start=float(s.sa.value()))
    def pick(s, k):
        s.key = k; s.combo.blockSignals(True); s.combo.setCurrentIndex(list(REGISTRY).index(k)); s.combo.blockSignals(False)
        s.sa.setEnabled(k != "none"); s.sd.setEnabled(k not in ("none", "cmd")); s.si.setEnabled(k in ("spoof", "dos", "replay")); s.cdesc.setText(REGISTRY[k].desc); s.reset()
    def reset(s, *_):
        s.timer.stop(); s.running = False; s.btn.setText("Run"); s.sim = Simulation(s.cfg()); s.shown = 0; s.log.clear(); k = s.key
        s.al.setText(f"Attack starts at: <b>{s.sa.value()} s</b> (the drone reaches the target at about 44 s)" if k != "none" else "Attack start: not used (baseline)")
        s.dl.setText(f"Effect duration: <b>{s.sd.value() * 5} s</b>" if s.sd.isEnabled() else "Effect duration: not used in this scenario")
        s.il.setText(f"{REGISTRY[k].param_label}: <b>{s.si.value()}</b>" if s.si.isEnabled() else "Intensity: not used in this scenario"); s.refresh()
    def toggle(s):
        if s.sim.ended: s.reset()
        s.running = not s.running; s.btn.setText("Pause" if s.running else "Run"); s.timer.start() if s.running else s.timer.stop()
    def tick(s):
        for _ in range(s.speed):
            if not s.sim.ended: s.sim.step()
        s.phase += 1.1; s.refresh()
        if s.sim.ended: s.timer.stop(); s.running = False; s.btn.setText("Replay")
    def brief(s):
        dialog(s, "Mission briefing", f"<h3 style='color:{BLUE}'>Example mission: unauthorized drone vs. Refinery Site Alpha</h3>"
               f"<p><b>Protected area.</b> A fuel tank farm inside a 170 m no-fly zone. A public car park (amber box) lies to the south-east and must stay clear.</p>"
               f"<p><b>Hostile drone's objective.</b> Launch from the south-west, fly via Waypoint 1 to the tank farm (about 660 m, 44 s) and hover in the green <b>photo zone</b> (25 m radius) taking <b>5 photos</b>, one every 2 s. A photo only counts if the drone is really inside the photo zone.</p>"
               f"<p><b>Defence objective.</b> Make that mission fail with a simulated cyber effect: fewer than 5 valid photos. The effect starts at the time you choose, ideally as the drone arrives at the target. An effect that starts too late (after the photos are taken) fails to stop the mission.</p>"
               f"<p><b>Safety.</b> The drone must never be pushed into the public area. The safety interlock withdraws the effect if it gets close.</p>"
               f"<p><b>Defence succeeds if</b> the mission fails and there is no safety breach. <b>Defence fails if</b> the drone gets all 5 photos or enters the public area.</p>")
    def explain(s):
        k = s.key; dialog(s, "Explain this effect", f"<h3 style='color:{BLUE}'>{REGISTRY[k].name}</h3>" + "".join(f"<p><b style='color:{BLUE}'>{h}</b><br>{t}</p>" for h, t in INFO[k]), 520)
    def refresh(s):
        m = s.sim; s.map.sim, s.map.phase, s.chart.sim = m, s.phase, m; s.map.update(); s.chart.update(); sf = m.safety.unsafe_time > 0; d = m.monitor.det_time; ph = m.uav.photos; v = sum(1 for q in ph if q[1])
        s.phot.setText("Photos&nbsp; " + "".join(f"<span style='color:{(GREEN if ph[i][1] else RED) if i < len(ph) else MUTED}'>{'●' if i < len(ph) else '○'}</span> " for i in range(PHOTOS_NEEDED)))
        s.k["Time"].set(f"{m.t:.1f} s"); s.k["UAV mode"].set(m.uav.mode); s.k["Photos"].set(f"{v}/{len(ph)} valid" if ph else f"0/{PHOTOS_NEEDED}", RED if len(ph) > v else (GREEN if ph else FG)); s.k["Link"].set("OK" if m.link_ok else "LOST", GREEN if m.link_ok else RED)
        s.k["e(k)"].set(f"{m.monitor.e:.0f} m"); s.k["Detected"].set("No" if d is None else f"{d:.1f} s", MUTED if d is None else AMBER); s.k["Safety"].set("BREACH" if sf else "SAFE", RED if sf else GREEN); s.k["To target"].set(f"{np.linalg.norm(m.uav.pos - TARGET):.0f} m")
        st = m.decision.stage; on = [st != "MONITOR", st in ("AUTH", "ENGAGED", "BLOCKED"), m.eff_start is not None, m.eff_start is not None and m.t > m.eff_start + 1, d is not None, m.ended]
        for i, (q, o) in enumerate(zip(s.pills, on)): q.setProperty("st", ("bad" if (i == 1 and st == "BLOCKED") else "on") if o else "off"); q.style().unpolish(q); q.style().polish(q)
        for t, tx, kd in m.log[s.shown:]: s.log.append(f'<span style="color:{LOGC[kd]}">[{t:5.1f}s] {tx}</span>')
        s.shown = len(m.log)


class BatchTab(QWidget):
    COLS = ["Scenario", "Mission completed %", "Mission failed %", "Valid photos (of 5)", "Detection delay (s)", "Unsafe %"]
    def __init__(s, live):
        super().__init__(); s.live, s.rows, s.cm = live, None, None; root = QVBoxLayout(s); root.setContentsMargins(0, 10, 0, 0); root.setSpacing(10)
        c, l = mk_card(); r = QHBoxLayout(); r.setSpacing(10); l.addLayout(r)
        r.addWidget(label("Runs randomized trials of every scenario with the Live-tab settings and compares each attack with the baseline.", "muted", False), 1)
        r.addWidget(QLabel("Trials per scenario")); s.n = QSpinBox(); s.n.setRange(10, 200); s.n.setValue(30); r.addWidget(s.n)
        s.btn = QPushButton("Run batch"); s.btn.setObjectName("primary"); s.btn.clicked.connect(s.start); s.mb = QPushButton("Detection metrics"); s.mb.setEnabled(False); s.mb.clicked.connect(s.metrics); s.csv = QPushButton("Save CSV"); s.csv.setEnabled(False); s.csv.clicked.connect(s.save)
        for q in (s.btn, s.mb, s.csv): r.addWidget(q)
        s.pb = QProgressBar(); s.pb.setRange(0, 100); s.pb.setFixedWidth(170); s.pb.setTextVisible(False); r.addWidget(s.pb); root.addWidget(c)
        tc, tl = mk_card(); s.tb = QTableWidget(0, len(s.COLS)); s.tb.setHorizontalHeaderLabels(s.COLS); s.tb.verticalHeader().setVisible(False); s.tb.setAlternatingRowColors(True); s.tb.setEditTriggers(QTableWidget.NoEditTriggers); s.tb.setSelectionMode(QTableWidget.NoSelection)
        s.tb.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch); s.tb.verticalHeader().setDefaultSectionSize(38); s.tb.setFixedHeight(42 + 5 * 38); tl.addWidget(s.tb)
        s.find = label("", ""); tl.addWidget(s.find); root.addWidget(tc); cc, cl = mk_card(); s.bar = BarChart(); cl.addWidget(s.bar); root.addWidget(cc, 1)
    def start(s):
        s.btn.setEnabled(False); s.pb.setValue(0); s.w = Worker(replace(s.live.cfg(), seed=7), s.n.value()); s.w.prog.connect(lambda v: s.pb.setValue(int(v * 100))); s.w.done.connect(s.show); s.w.start()
    def show(s, rows, cm):
        s.rows, s.cm = rows, cm; s.btn.setEnabled(True); s.csv.setEnabled(True); s.mb.setEnabled(True); s.tb.setRowCount(len(rows)); top = max(rows[1:], key=lambda r: r["disruption"]); f = lambda v: "-" if v != v else f"{v:.1f}"
        for i, r in enumerate(rows):
            for j, v in enumerate([r["scenario"]] + [f(r[k]) for k in ("completion", "disruption", "photos", "delay", "safety")]):
                it = QTableWidgetItem(v); it.setTextAlignment(Qt.AlignVCenter | (Qt.AlignLeft if j == 0 else Qt.AlignCenter))
                if r is rows[0]: it.setForeground(col(GREEN))
                elif r is top: it.setForeground(col(RED))
                s.tb.setItem(i, j, it)
        s.find.setText(f"<b>Most effective attack:</b> {top['scenario']} made the photo mission fail in <b>{top['disruption']:.0f}%</b> of {rows[0]['trials']} trials (red row). Baseline success: <b>{rows[0]['completion']:.0f}%</b> (green row).")
        s.bar.rows = rows; s.bar.update()
    def metrics(s):
        c = s.cm; dialog(s, "Detection metrics", f"<h3 style='color:{BLUE}'>How good is the monitor? (rule-based detector)</h3><p>Label = an effect was engaged. Prediction = the monitor raised an alarm.</p>"
            f"<table cellpadding='8'><tr><td></td><td><b>Alarm</b></td><td><b>No alarm</b></td></tr><tr><td>Effect engaged</td><td style='color:{GREEN}'>TP {c['TP']}</td><td style='color:{RED}'>FN {c['FN']}</td></tr><tr><td>No effect (baseline)</td><td style='color:{RED}'>FP {c['FP']}</td><td style='color:{GREEN}'>TN {c['TN']}</td></tr></table>"
            f"<p>Accuracy <b>{c['accuracy']:.1%}</b> &nbsp; Precision <b>{c['precision']:.1%}</b> &nbsp; Recall <b>{c['recall']:.1%}</b><br>F1-score <b>{c['f1']:.1%}</b> &nbsp; False positive rate <b>{c['fpr']:.1%}</b></p>", 460)
    def save(s):
        p, _ = QFileDialog.getSaveFileName(s, "Save results", "batch_results.csv", "CSV (*.csv)")
        if p and s.rows: save_csv(s.rows, p); QMessageBox.information(s, "Saved", f"Results saved to\n{p}")


class Window(QWidget):
    def __init__(s):
        super().__init__(); s.setObjectName("root"); s.setWindowTitle("Cyberattack-Based Anti-Drone Simulator"); l = QVBoxLayout(s); l.setContentsMargins(16, 10, 16, 10); l.setSpacing(2)
        h = QHBoxLayout(); t = QLabel("Cyberattack-Based Anti-Drone Simulator"); t.setStyleSheet("font-size:21px;font-weight:700;"); b = QLabel("SIMULATION ONLY: no real UAV, radio link or GNSS signal"); b.setStyleSheet(f"background:{AMBER};color:#0b1118;border-radius:10px;padding:3px 12px;font-weight:700;font-size:11px;")
        c = QLabel("CCY4301 Cyber-Physical Systems Security"); c.setObjectName("muted"); h.addWidget(t); h.addSpacing(12); h.addWidget(b); h.addStretch(); h.addWidget(c); l.addLayout(h)
        s.live = LiveTab(); s.batch = BatchTab(s.live); tabs = QTabWidget(); tabs.addTab(s.live, "Live simulation"); tabs.addTab(s.batch, "Batch evaluation"); l.addWidget(tabs); s.setMinimumSize(1150, 680)


def run():
    app = QApplication(sys.argv); app.setStyleSheet(QSS); w = Window(); w.showMaximized(); sys.exit(app.exec())
