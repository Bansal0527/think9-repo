"""Generate Think9 Track 5 slide deck PDF."""

from pathlib import Path

from fpdf import FPDF

OUT = Path(__file__).resolve().parent.parent / "docs" / "Think9_Track5_Slide_Deck.pdf"

INK = (15, 23, 42)
MUTED = (100, 116, 139)
ACCENT = (27, 77, 110)
WHITE = (255, 255, 255)
WASH = (245, 247, 250)
LINE = (226, 232, 240)


class Deck(FPDF):
    def __init__(self):
        super().__init__(orientation="L", unit="mm", format="A4")
        self.set_auto_page_break(auto=False)
        self.set_margins(18, 16, 18)

    def new_slide(self):
        self.add_page()
        self.set_fill_color(*WASH)
        self.rect(0, 0, 297, 210, "F")
        self.set_fill_color(*ACCENT)
        self.rect(0, 0, 297, 3.2, "F")

    def footer_meta(self, page_label: str):
        self.set_text_color(*MUTED)
        self.set_font("Helvetica", "", 9)
        self.set_xy(18, 198)
        self.cell(120, 6, "Think9 AI Challenge  |  Track 5", align="L")
        self.set_xy(160, 198)
        self.cell(120, 6, page_label, align="R")

    def kicker(self, text: str):
        self.set_xy(18, 18)
        self.set_text_color(*ACCENT)
        self.set_font("Helvetica", "B", 11)
        self.cell(0, 7, text.upper())

    def slide_title(self, text: str, y: float = 30):
        self.set_xy(18, y)
        self.set_text_color(*INK)
        self.set_font("Helvetica", "B", 28)
        self.multi_cell(260, 12, text)

    def subtitle(self, text: str, y: float | None = None):
        if y is not None:
            self.set_y(y)
        self.set_x(18)
        self.set_text_color(*MUTED)
        self.set_font("Helvetica", "", 14)
        self.multi_cell(250, 7, text)

    def body(self, text: str, y: float | None = None, size: int = 13):
        if y is not None:
            self.set_y(y)
        self.set_x(18)
        self.set_text_color(*INK)
        self.set_font("Helvetica", "", size)
        self.multi_cell(260, 7, text)

    def bullet(self, items, y: float | None = None, size: int = 13):
        if y is not None:
            self.set_y(y)
        self.set_text_color(*INK)
        self.set_font("Helvetica", "", size)
        for item in items:
            self.set_x(22)
            self.cell(5, 8, "-")
            self.multi_cell(250, 8, item)

    def card(self, x, y, w, h, heading, body):
        self.set_fill_color(*WHITE)
        self.set_draw_color(*LINE)
        self.rect(x, y, w, h, "DF")
        self.set_xy(x + 6, y + 6)
        self.set_text_color(*ACCENT)
        self.set_font("Helvetica", "B", 11)
        self.cell(w - 12, 6, heading)
        self.set_xy(x + 6, y + 16)
        self.set_text_color(*INK)
        self.set_font("Helvetica", "", 11)
        self.multi_cell(w - 12, 5.5, body)


def build() -> Path:
    pdf = Deck()

    # 1 Title
    pdf.new_slide()
    pdf.kicker("Think9  |  AI & Intelligence Challenge")
    pdf.slide_title("Feedback & Quality Hub", y=48)
    pdf.subtitle(
        "Central consumer feedback intelligence across 30+ brands.\n"
        "Track 5  ·  Autonomous Customer Feedback & Product Quality Hub",
        y=78,
    )
    pdf.set_y(120)
    pdf.set_x(18)
    pdf.set_text_color(*MUTED)
    pdf.set_font("Helvetica", "", 12)
    pdf.multi_cell(
        240,
        6,
        "Submission includes: problem framing, architecture, working POC, 30-day plan",
    )
    pdf.footer_meta("1 / 8")

    # 2 Problem
    pdf.new_slide()
    pdf.kicker("01  Problem & Opportunity")
    pdf.slide_title("Feedback is trapped in brand silos", y=28)
    pdf.subtitle(
        "Marketplaces, support chats, and social bury quality fires and growth ideas.",
        y=52,
    )
    pdf.card(
        18,
        78,
        82,
        72,
        "Slow detection",
        "Bad batches ship longer. Refunds climb. Trust erodes before Quality sees the pattern.",
    )
    pdf.card(
        108,
        78,
        82,
        72,
        "No cross-brand view",
        "Shared packaging and logistics vendors never get renegotiated at portfolio scale.",
    )
    pdf.card(
        198,
        78,
        81,
        72,
        "Lost growth hooks",
        "Feature asks die in DMs and reviews instead of reaching a roadmap.",
    )
    pdf.footer_meta("2 / 8")

    # 3 Why agentic
    pdf.new_slide()
    pdf.kicker("01  Problem & Opportunity")
    pdf.slide_title("Why an agentic system", y=28)
    pdf.bullet(
        [
            "Work is continuous, multi-source, and cross-brand.",
            "Humans cannot triage portfolio-scale feedback in real time.",
            "Agents draft classification, themes, and alerts.",
            "Humans stay on the release decision (HITL approve / dismiss).",
        ],
        y=60,
        size=14,
    )
    pdf.footer_meta("3 / 8")

    # 4 Architecture
    pdf.new_slide()
    pdf.kicker("02  System Architecture")
    pdf.slide_title("Central pipeline across brands", y=28)
    steps = [
        ("Ingest", "Normalize\nbrand / SKU"),
        ("Classify", "Category\nseverity"),
        ("Cluster", "Cross-brand\nthemes"),
        ("Alert", "Draft\nurgent items"),
        ("HITL", "Approve\nor dismiss"),
        ("Notify", "Brand &\nproduct teams"),
    ]
    x = 18
    for i, (h, b) in enumerate(steps):
        pdf.set_fill_color(*WHITE)
        pdf.set_draw_color(*LINE)
        pdf.rect(x, 62, 38, 42, "DF")
        pdf.set_xy(x + 2, 66)
        pdf.set_text_color(*ACCENT)
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(34, 6, h, align="C")
        pdf.set_xy(x + 2, 78)
        pdf.set_text_color(*INK)
        pdf.set_font("Helvetica", "", 10)
        pdf.multi_cell(34, 5, b, align="C")
        if i < len(steps) - 1:
            pdf.set_text_color(*MUTED)
            pdf.set_xy(x + 38, 78)
            pdf.set_font("Helvetica", "B", 14)
            pdf.cell(6, 6, ">", align="C")
        x += 44

    pdf.body(
        "HITL is mandatory: nothing notifies a brand team until approved.",
        y=120,
        size=13,
    )
    pdf.bullet(
        [
            "Sources: reviews, support chats, social, email",
            "Value: shared failure modes and portfolio growth hooks",
        ],
        y=138,
        size=13,
    )
    pdf.footer_meta("4 / 8")

    # 5 POC
    pdf.new_slide()
    pdf.kicker("03  Proof of Concept")
    pdf.slide_title("Working demo shipped", y=28)
    pdf.subtitle("Run:  streamlit run app.py", y=52)
    pdf.card(
        18,
        72,
        125,
        90,
        "What it does",
        "Ingests sample feedback across 5 brands.\n"
        "Classifies issues and severity.\n"
        "Clusters cross-brand themes.\n"
        "Queues alerts for human approval.",
    )
    pdf.card(
        152,
        72,
        127,
        90,
        "Demo data",
        "Brands: AuraGlow, PureSip, NestWell,\n"
        "FitFuel, SoftPaws\n"
        "Channels: review, chat, social, email\n"
        "~40 items  |  10 themes  |  HITL queue",
    )
    pdf.footer_meta("5 / 8")

    # 6 Demo flow
    pdf.new_slide()
    pdf.kicker("03  Proof of Concept")
    pdf.slide_title("2-minute demo flow", y=28)
    pdf.bullet(
        [
            "Overview: severity mix across brands",
            "Themes: packaging and quality spanning brands",
            "Alerts: approve a critical item in the HITL queue",
            "Close: path from POC to live connectors in 30 days",
        ],
        y=62,
        size=15,
    )
    pdf.footer_meta("6 / 8")

    # 7 30-day plan
    pdf.new_slide()
    pdf.kicker("04  Implementation Plan")
    pdf.slide_title("30-day MVP roadmap", y=28)
    pdf.card(
        18,
        58,
        128,
        50,
        "Week 1",
        "Postgres schema. Two live connectors. Labeled eval set targeting 80%+ accuracy.",
    )
    pdf.card(
        152,
        58,
        127,
        50,
        "Week 2",
        "Embedding clusters. Slack stub. First real cross-brand insight.",
    )
    pdf.card(
        18,
        116,
        128,
        50,
        "Week 3",
        "HITL UI. Approve routes to Slack/Linear. Audit trail.",
    )
    pdf.card(
        152,
        116,
        127,
        50,
        "Week 4",
        "Social/email ingest. Auto-escalation. Expand 5 to 15 brands.",
    )
    pdf.footer_meta("7 / 8")

    # 8 Close
    pdf.new_slide()
    pdf.kicker("Close")
    pdf.slide_title("One hub. Many brands.\nFaster quality response.", y=40)
    pdf.subtitle(
        "Stack: Python, LangGraph/Temporal, Postgres/pgvector, Next.js, Slack",
        y=88,
    )
    pdf.set_y(118)
    pdf.set_x(18)
    pdf.set_text_color(*INK)
    pdf.set_font("Helvetica", "B", 14)
    pdf.multi_cell(250, 8, "Repo: think9-feedback-hub")
    pdf.set_x(18)
    pdf.set_text_color(*MUTED)
    pdf.set_font("Helvetica", "", 12)
    pdf.multi_cell(250, 7, "Docs: architecture, 30-day plan, and this slide deck")
    pdf.footer_meta("8 / 8")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(OUT))
    return OUT


if __name__ == "__main__":
    path = build()
    print(path)
    print(f"size={path.stat().st_size}")
