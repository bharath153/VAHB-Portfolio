#!/usr/bin/env python3
"""Build the portfolio case study from the included figures and summary data."""

import csv
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parents[1]
W, H = A4
M = 45
NAVY = colors.HexColor("#14283f")
TEAL = colors.HexColor("#087f83")
ORANGE = colors.HexColor("#c05e24")
INK = colors.HexColor("#263b4d")
MUTED = colors.HexColor("#506777")
PALE = colors.HexColor("#eaf3f3")
LINE = colors.HexColor("#dce4e9")


def text(c, x, top, value, size=11, font="Helvetica", color=INK):
    c.setFillColor(color)
    c.setFont(font, size)
    c.drawString(x, H - top - size, value)


def paragraph(c, top, value, size=11, leading=16, width=W - 2 * M, x=M, color=INK):
    style = ParagraphStyle("body", fontName="Helvetica", fontSize=size,
                           leading=leading, textColor=color, alignment=TA_LEFT)
    p = Paragraph(value, style)
    _, height = p.wrap(width, H)
    p.drawOn(c, x, H - top - height)
    return top + height


def rect(c, x, top, width, height, color, radius=0):
    c.setFillColor(color)
    if radius:
        c.roundRect(x, H - top - height, width, height, radius, stroke=0, fill=1)
    else:
        c.rect(x, H - top - height, width, height, stroke=0, fill=1)


def figure(c, name, top, width):
    image = ImageReader(str(ROOT / "figures" / f"{name}.png"))
    iw, ih = image.getSize()
    height = width * ih / iw
    c.drawImage(image, (W - width) / 2, H - top - height, width, height, mask="auto")
    return top + height


def footer(c, page):
    rect(c, M, H - 42, W - 2 * M, 0.7, LINE)
    text(c, M, H - 32, "VAHB  /  Software simulation case study", 8, color=MUTED)
    text(c, W - M - 12, H - 32, str(page), 8, color=MUTED)
    c.showPage()


def header(c, number, title):
    rect(c, 0, 0, W, 87, NAVY)
    rect(c, M, 22, 24, 3, TEAL)
    text(c, M + 33, 17, f"VAHB  /  {number}", 9, "Helvetica-Bold", colors.white)
    text(c, M, 40, title, 23, "Helvetica-Bold", colors.white)


def main():
    c = canvas.Canvas(str(ROOT / "VAHB_Portfolio_Summary.pdf"), pagesize=A4)
    c.setTitle("VAHB - Automotive Bench Simulation Case Study")
    c.setAuthor("Bharath Kanaiah Parthiban")
    c.setSubject("Software-only ACC interface and diagnostic studies")

    # Page 1
    rect(c, 0, 0, W, 172, NAVY)
    rect(c, M, 25, 28, 3, TEAL)
    text(c, M + 37, 19, "ENGINEERING CASE STUDY", 9, "Helvetica-Bold", colors.white)
    text(c, M, 47, "Virtual Automotive HIL Bench", 25, "Helvetica-Bold", colors.white)
    text(c, M, 86, "Software simulation and passive diagnostics", 14, color=colors.white)
    text(c, M, 130, "Bharath Kanaiah Parthiban  |  MATLAB/Simulink and Python", 10,
         color=colors.white)
    text(c, M, 195, "Research question", 16, "Helvetica-Bold", NAVY)
    paragraph(c, 223, "How do modeled delay, sampling, conversion and faults affect a simulated "
              "adaptive cruise control (ACC) loop? VAHB studies selected interface behaviours "
              "and checks diagnostic responses using software simulation and offline replay.")
    text(c, M, 294, "Simplified architecture", 16, "Helvetica-Bold", NAVY)
    end = figure(c, "architecture", 320, W - 2 * M)
    paragraph(c, end + 10, "The passive monitor observes delivered signals. It does not modify "
              "the controller commands in this architecture.", 10, 14, color=MUTED)
    text(c, M, 560, "Evidence at a glance", 16, "Helvetica-Bold", NAVY)
    cards = [
        ("E01", "0 mismatch", "Reported reference comparison"),
        ("E02", "0.227 to 0.263 m", "Gap RMSE, 0 to 100 ms on both paths"),
        ("E10", "480 streams", "Offline replay conditions"),
    ]
    gap = 9
    cw = (W - 2 * M - 2 * gap) / 3
    for i, (tag, value, note) in enumerate(cards):
        x = M + i * (cw + gap)
        rect(c, x, 591, cw, 85, PALE, 7)
        text(c, x + 10, 600, tag, 9, "Helvetica-Bold", TEAL)
        text(c, x + 10, 616, value, 14, "Helvetica-Bold", NAVY)
        paragraph(c, 637, escape(note), 8, 11, cw - 20, x + 10, MUTED)
    text(c, M, 699, "Scope", 14, "Helvetica-Bold", NAVY)
    paragraph(c, 723, "The bench is software-only. No physical ECU or dSPACE counterpart was "
              "measured. Real-time behaviour and automotive safety remain unvalidated.", 10, 15)
    footer(c, 1)

    # Page 2
    header(c, "RESULTS  /  02", "Timing and conversion")
    text(c, M, 105, "E02  /  Delay sweep", 16, "Helvetica-Bold", NAVY)
    end = figure(c, "e02_delay", 132, W - 2 * M - 12)
    paragraph(c, end + 8, "At equilibrium start, the full-run gap RMSE rose from 0.2272 m with "
              "zero added delay to 0.2626 m with 100 ms on both paths. Input-only and "
              "output-only results coincide under the tested timing and controller.", 10, 14)
    text(c, M, 426, "E05  /  Quantization", 16, "Helvetica-Bold", NAVY)
    end = figure(c, "e05_quantization", 452, W - 2 * M - 12)
    paragraph(c, end + 8, "At 8 bits, the maximum gap difference from the reference was "
              "about 0.454 m for input conversion and 0.036 m for command conversion. "
              "The plot uses a logarithmic vertical scale. The effect depends on the "
              "modeled channels and controller.", 10, 14)
    footer(c, 2)

    # Page 3
    header(c, "DIAGNOSTICS  /  03", "Alarm burden and blind spots")
    text(c, M, 104, "E09  /  Causal windows", 16, "Helvetica-Bold", NAVY)
    end = figure(c, "e09_windows", 126, W - 2 * M - 30)
    paragraph(c, end + 7, "At 0.75 m/s, wider windows reduced healthy alarm occupancy "
              "for the tested noise cases and increased it for 8-bit input replay. "
              "Noise curves average 20 seeds; the 8-bit replay is deterministic.", 10, 14)
    text(c, M, 405, "E10  /  Higher noise, 12-bit input", 15, "Helvetica-Bold", NAVY)
    paragraph(c, 430, "Paired offline replays compare four candidates. Occupancy is the "
              "fraction of evaluated samples in alarm, expressed as a percentage.", 10, 14)
    with (ROOT / "data" / "e10_candidates.csv").open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    widths = (72, 81, 102, 110, 110)
    labels = ("Window (ms)", "Threshold", "Healthy %", "Slow ramp %", "Fast ramp %")
    x0, top, rh = M, 474, 24
    rect(c, x0, top, sum(widths), rh, NAVY)
    x = x0
    for width, label in zip(widths, labels):
        text(c, x + 5, top + 6, label, 8, "Helvetica-Bold", colors.white)
        x += width
    for i, row in enumerate(rows):
        y = top + (i + 1) * rh
        if i % 2 == 0:
            rect(c, x0, y, sum(widths), rh, PALE)
        values = (row["window_ms"], row["threshold_mps"],
                  row["healthy_occupancy_pct"], row["slow_ramp_occupancy_pct"],
                  row["fast_ramp_occupancy_pct"])
        x = x0
        for width, value in zip(widths, values):
            text(c, x + 5, y + 6, value, 8, color=INK)
            x += width
    paragraph(c, 605, "Thresholds are in m/s. Low healthy occupancy can coincide with "
              "weak sustained fault coverage. A brief alarm does not establish reliable "
              "fault identification.", 10, 14)
    text(c, M, 651, "Limits and evidence", 15, "Helvetica-Bold", NAVY)
    paragraph(c, 676, "The study covers one longitudinal scenario and selected faults. "
              "Fresh timestamps can accompany incorrect measurements. An equilibrium stuck "
              "value can be indistinguishable from a healthy signal. The plots reconstruct "
              "summary coordinates from the VAHB Research Report v1.0, with an evidence "
              "cutoff of 30 October 2026. They are not raw traces or new simulation runs.",
              10, 15)
    paragraph(c, 754, "See EVIDENCE.md for definitions and provenance. Physical fidelity, "
              "real-time execution and safety are outside the verified scope.",
              8.5, 12, color=MUTED)
    footer(c, 3)
    c.save()


if __name__ == "__main__":
    main()
