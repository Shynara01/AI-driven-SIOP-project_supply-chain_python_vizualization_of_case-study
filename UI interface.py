
from PIL import Image, ImageDraw, ImageFont
import textwrap

W, H = 1600, 1000
img = Image.new("RGB", (W, H), "white")
draw = ImageDraw.Draw(img)

#  Font loading 
def safe_font(font_name, size, bold=False):
    try:
        if bold:
            return ImageFont.truetype("arialbd.ttf", size)
        return ImageFont.truetype("arial.ttf", size)
    except OSError:
        try:
            # fallback: DejaVu (common on Linux / Anaconda)
            name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
            return ImageFont.truetype(name, size)
        except OSError:
            return ImageFont.load_default()

title_font = safe_font("arial", 40, bold=True)
h2_font = safe_font("arial", 28, bold=True)
h3_font = safe_font("arial", 22)
body_font = safe_font("arial", 18)
small_font = safe_font("arial", 16)
bold_36 = safe_font("arial", 36, bold=True)

padding = 20
sidebar_w = 380
header_h = 90
kpi_h = 120
tab_h = 46
draw.rectangle([0, 0, W, header_h], outline="black", width=2, fill="#f4f4f4")
draw.text((padding, 22), "🤖 Touchless Exception Handling Bot", font=title_font, fill="black")
draw.text((padding, 62), "Autonomous triggers → actions → minimal human intervention", font=small_font, fill="black")

draw.rectangle([0, header_h, sidebar_w, H], outline="black", width=2, fill="#fbfbfb")
draw.text((padding, header_h + 16), "⚙️ Controls", font=h2_font, fill="black")

y = header_h + 60
def section(label):
    global y
    draw.text((padding, y), label, font=h3_font, fill="black")
    y += 30

def slider(label):
    global y
    draw.text((padding + 8, y), label, font=body_font, fill="black")
    y += 10
    x0, x1 = padding + 8, sidebar_w - padding - 20
    draw.line([x0, y + 20, x1, y + 20], fill="black", width=4)
    tx = x0 + int(0.6 * (x1 - x0))
    draw.ellipse([tx - 8, y + 12, tx + 8, y + 28], outline="black", width=2, fill="#eaeaea")
    y += 50

def divider():
    global y
    draw.line([padding, y, sidebar_w - padding, y], fill="black", width=1)
    y += 14

section("Dataset")
slider("Number of suppliers: 6")
slider("Number of SKUs: 40")
slider("Lead-time history (days): 21")
divider()
section("Trigger thresholds")
slider("Forecast deviation threshold: 20%")
slider("OTIF threshold: 98%")
slider("Lead-time z-score threshold: 3.0")
divider()
draw.rectangle([padding, y, sidebar_w - padding, y + 34], outline="black", width=2, fill="#efefef")
draw.text((padding + 12, y + 7), "🔁 Regenerate sample data", font=body_font, fill="black")

main_x0 = sidebar_w
draw.rectangle([main_x0, header_h, W, H], outline="black", width=2, fill="white")

kpi_y0 = header_h + padding
kpi_gap = 18
card_w = (W - main_x0 - padding * 2 - kpi_gap * 3) // 4
card_h = kpi_h
x = main_x0 + padding
kpi_titles = ["Exceptions", "A-class share", "OTIF breaches", "DoS out-of-band"]
kpi_values = ["27", "41%", "9", "6"]
for i in range(4):
    draw.rounded_rectangle([x, kpi_y0, x + card_w, kpi_y0 + card_h], radius=16, outline="black", width=2, fill="#fafafa")
    draw.text((x + 20, kpi_y0 + 16), kpi_titles[i], font=h3_font, fill="black")
    draw.text((x + 20, kpi_y0 + 62), kpi_values[i], font=bold_36, fill="black")
    x += card_w + kpi_gap

tabs_y = kpi_y0 + card_h + padding
tab_labels = ["📋 Exceptions", "📦 Inventory & Supply", "🧰 Rules & Playbooks", "📝 Action Log"]
tab_w = 260
tx = main_x0 + padding
for i, lbl in enumerate(tab_labels):
    fill = "#ffffff" if i == 0 else "#f3f3f3"
    draw.rectangle([tx, tabs_y, tx + tab_w, tabs_y + tab_h], outline="black", width=2, fill=fill)
    draw.text((tx + 14, tabs_y + 12), lbl, font=body_font, fill="black")
    tx += tab_w - 1

content_y0 = tabs_y + tab_h
tbl_x0, tbl_y0 = main_x0 + padding + 12, content_y0 + 16
cols = ["Rule", "Supplier", "SKU", "ABC", "Metric", "ProposedAction", "Automation", "Decision"]
col_w = [210, 120, 120, 70, 170, 320, 260, 150]

cx = tbl_x0
for i, c in enumerate(cols):
    draw.rectangle([cx, tbl_y0, cx + col_w[i], tbl_y0 + 36], outline="black", width=1, fill="#f6f6f6")
    draw.text((cx + 8, tbl_y0 + 9), c, font=small_font, fill="black")
    cx += col_w[i]

sample_rows = [
    ["Forecast deviation ≥ 20%", "S03", "SKU-0012", "A", "Deviation=34%", "Increase Safety Stock by 17%; Re-plan", "APS update; planner FYI", "Auto-resolve"],
    ["OTIF < 98%", "S07", "SKU-0045", "B", "OTIF=93.5%", "Auto-expedite late POs; Launch 8D", "Supplier email; create 8D", "Escalate"],
    ["Lead-time spike (z ≥ 3)", "S02", "SKU-0101", "A", "z=3.6, LT=28d", "Flag alt-source / split PO", "Teams card to supplier mgr", "Auto-resolve"],
    ["DoS below min", "S01", "SKU-0008", "A", "DoS=4.2 < 7", "Create replenishment / expedite", "Create PO/TO proposal", "Auto-resolve"],
    ["DoS above max", "S05", "SKU-0032", "C", "DoS=58.0 > 45", "Push-out/cancel POs or promo", "Propose PO push-out", "Dismiss"],
]

row_h = 44
y = tbl_y0 + 36
for r in sample_rows:
    cx = tbl_x0
    for i, val in enumerate(r):
        draw.rectangle([cx, y, cx + col_w[i], y + row_h], outline="black", width=1, fill="#ffffff")
        txt = textwrap.shorten(str(val), width=int(col_w[i] / 8), placeholder="…")
        draw.text((cx + 8, y + 10), txt, font=small_font, fill="black")
        cx += col_w[i]
    y += row_h

btn_w, btn_h = 200, 40
btn_x = W - padding - btn_w - 20
btn_y = y + 20
draw.rounded_rectangle([btn_x, btn_y, btn_x + btn_w, btn_y + btn_h], radius=10, outline="black", width=2, fill="#efefef")
draw.text((btn_x + 16, btn_y + 10), "✅ Apply decisions", font=body_font, fill="black")

foot = "Demo visualization • Sidebar (controls) | KPIs | Exceptions table | Tabs for Inventory, Rules, and Action Log"
draw.text((main_x0 + padding, H - padding - 22), textwrap.fill(foot, width=130), font=small_font, fill="black")

output_path = "touchless_bot_ui_mock_fixed.png"
img.save(output_path)
print(f"✅ Visualization created: {output_path}")
