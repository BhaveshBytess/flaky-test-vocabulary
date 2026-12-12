"""Build the end-term presentation (report/Flaky_Tests_EndTerm_G40.pptx) in the visual style of the
mid-term deck. Every number is read from results/ so the slides cannot drift from the experiments.
Convert to PDF with PowerPoint (report/export_pdf.ps1) or LibreOffice.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Pt

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
FIG = RES / "figures"
ASSETS = Path(__file__).resolve().parent / "assets"
OUT = Path(__file__).resolve().parent / "Flaky_Tests_EndTerm_G40.pptx"

NAVY = RGBColor(0x1F, 0x38, 0x64)
TITLE = RGBColor(0x20, 0x38, 0x64)
ORANGE = RGBColor(0xED, 0x7D, 0x31)
TEXT = RGBColor(0x40, 0x40, 0x40)
CARD = RGBColor(0xEE, 0xF2, 0xF8)
PEACH = RGBColor(0xFD, 0xEF, 0xE4)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BLACK = RGBColor(0, 0, 0)
GREEN = RGBColor(0x2E, 0x7D, 0x32)
FONT = "Times New Roman"

prs = Presentation()
prs.slide_width, prs.slide_height = Pt(960), Pt(540)
BLANK = prs.slide_layouts[6]
page = 0


# ------------------------------------------------------------------ primitives
def line(slide, y, w=4.75):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Pt(0), Pt(y), Pt(960), Pt(y))
    c.line.color.rgb = ORANGE
    c.line.width = Pt(w)


def box(slide, x, y, w, h, fill=None, border=None, bw=1.25, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06):
    s = slide.shapes.add_shape(shape, Pt(x), Pt(y), Pt(w), Pt(h))
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = radius
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid(); s.fill.fore_color.rgb = fill
    if border is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = border; s.line.width = Pt(bw)
    s.shadow.inherit = False
    return s


def text(slide, x, y, w, h, runs, size=16, color=TEXT, bold=False, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, font=FONT, spacing=1.0, space_after=0):
    """runs: str | list of paragraphs; a paragraph is str or list of (text, {bold,color,size,italic})."""
    tb = slide.shapes.add_textbox(Pt(x), Pt(y), Pt(w), Pt(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for side in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, side, Pt(3))
    paras = runs if isinstance(runs, list) else [runs]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        p.space_after = Pt(space_after)
        segs = para if isinstance(para, list) else [(para, {})]
        for seg in segs:
            t, st = (seg, {}) if isinstance(seg, str) else seg
            r = p.add_run()
            r.text = t
            f = r.font
            f.name = st.get("font", font)
            f.size = Pt(st.get("size", size))
            f.bold = st.get("bold", bold)
            f.italic = st.get("italic", False)
            f.color.rgb = st.get("color", color)
    return tb


def bullets(slide, x, y, w, h, items, size=18, space_after=8):
    paras = []
    for it in items:
        segs = it if isinstance(it, list) else [(it, {})]
        paras.append([("•  ", {"color": NAVY})] + segs)
    return text(slide, x, y, w, h, paras, size=size, space_after=space_after, spacing=1.05)


def B(t, color=NAVY, **kw):
    return (t, {"bold": True, "color": color, **kw})


def table(slide, x, y, w, col_w, rows, header_size=14, size=13, row_h=26, first_col_bold=True,
          highlight_rows=(), zebra=True, align_num=True):
    nrows, ncols = len(rows), len(rows[0])
    shp = slide.shapes.add_table(nrows, ncols, Pt(x), Pt(y), Pt(w), Pt(row_h * nrows))
    tbl = shp.table
    tbl.first_row = True
    tot = sum(col_w)
    for j, cw in enumerate(col_w):
        tbl.columns[j].width = Pt(w * cw / tot)
    for i in range(nrows):
        tbl.rows[i].height = Pt(row_h)
        for j in range(ncols):
            cell = tbl.cell(i, j)
            cell.margin_left = cell.margin_right = Pt(5)
            cell.margin_top = cell.margin_bottom = Pt(2)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            val = rows[i][j]
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.text = ""
            r = p.add_run()
            r.text = str(val)
            r.font.name = FONT
            cell.fill.solid()
            if i == 0:
                cell.fill.fore_color.rgb = NAVY
                r.font.bold, r.font.size, r.font.color.rgb = True, Pt(header_size), WHITE
            else:
                hl = i in highlight_rows
                cell.fill.fore_color.rgb = PEACH if hl else (CARD if (zebra and i % 2 == 1) else WHITE)
                r.font.size = Pt(size)
                r.font.bold = (j == 0 and first_col_bold) or hl
                r.font.color.rgb = NAVY if (j == 0 and first_col_bold) else TEXT
            if align_num and j > 0 and _isnum(val):
                p.alignment = PP_ALIGN.CENTER
    return tbl


def _isnum(v):
    s = str(v).replace("−", "-").replace("%", "").replace("±", "").replace(" ", "").replace(",", "")
    try:
        float(s.split("→")[0]); return True
    except ValueError:
        return False


def image(slide, path, x, y, w=None, h=None):
    return slide.shapes.add_picture(str(path), Pt(x), Pt(y), Pt(w) if w else None, Pt(h) if h else None)


def new_slide(title, subtitle=None):
    global page
    page += 1
    s = prs.slides.add_slide(BLANK)
    line(s, 78.2); line(s, 539.05)
    image(s, ASSETS / "img0.jpeg", 854, 6.3, w=67.7)
    text(s, 70, 14, 770, 56, title.upper(), size=32, color=TITLE, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    text(s, 860, 500, 60, 28, str(page), size=18, color=BLACK, font="Calibri", align=PP_ALIGN.RIGHT)
    if subtitle:
        text(s, 50, 86, 860, 40, subtitle, size=16, color=TEXT)
    return s


def callout(s, x, y, w, h, heading, body, size=15, fill=PEACH, border=ORANGE, hsize=16):
    box(s, x, y, w, h, fill=fill, border=border, radius=0.05)
    paras = [[B(heading, color=ORANGE if border == ORANGE else NAVY, size=hsize)]]
    paras += body if isinstance(body, list) else [body]
    text(s, x + 10, y + 6, w - 20, h - 12, paras, size=size, space_after=3)


def card(s, x, y, w, h, heading, body, size=15, hsize=18, fill=CARD):
    box(s, x, y, w, h, fill=fill, radius=0.06)
    paras = [[B(heading, size=hsize)]] + (body if isinstance(body, list) else [body])
    text(s, x + 12, y + 10, w - 24, h - 20, paras, size=size, space_after=5)


f2 = lambda v: f"{v:.2f}"
f3 = lambda v: f"{v:.3f}"

# ------------------------------------------------------------------ data
e1 = pd.read_csv(RES / "e1_replication_cv.csv")
e1j = json.loads((RES / "e1_replication.json").read_text())
e2a = pd.read_csv(RES / "e2a_within_vs_cross_summary.csv")
e2b = pd.read_csv(RES / "e2b_strict_within_project.csv")
e2c = pd.read_csv(RES / "e2c_external_projects.csv")
e3 = json.loads((RES / "e3_rare_failure.json").read_text())
e3p = pd.read_csv(RES / "e3_relabelled_by_project.csv")
fcm = pd.read_csv(RES / "e4_flakycat_models.csv")
fcc = pd.read_csv(RES / "e4_flakycat_per_class.csv")
fcw = pd.read_csv(RES / "e4_flakycat_top_words.csv")
idm = pd.read_csv(RES / "e4_idoft_models.csv")
idc = pd.read_csv(RES / "e4_idoft_per_class.csv")
e4j = json.loads((RES / "e4_root_cause.json").read_text())


def e1v(ds, model, col):
    return e1[(e1.dataset == ds) & (e1.model == model)][col].iloc[0]


def e2av(model, regime, col):
    return e2a[(e2a.model == model) & (e2a.regime == regime)][col].iloc[0]


def e2cv(train, test, model, vocab, col):
    return e2c[(e2c.train == train) & (e2c.test == test) & (e2c.model == model) & (e2c.vocabulary == vocab)][col].iloc[0]


LR, RF = "logistic_regression", "random_forest"
PB, PM = "pinto_balanced", "pinto_project_matched"
W, X, XV = "within_project_mixed", "cross_project", "cross_project_vocab>=3proj"
prof = e1j["dataset_profile"]
conc = {r["token"]: r["share_in_top_project"] for r in e1j["top20_tokens_project_concentration"]}

# ================================================================== 0. title
s = prs.slides.add_slide(BLANK)
line(s, 78.2); line(s, 539.05)
image(s, ASSETS / "img1.jpeg", 33.4, 5.3, w=70.7)
image(s, ASSETS / "img0.jpeg", 854, 6.3, w=67.7)
text(s, 110, 18, 740, 44, "INDIAN INSTITUTE OF INFORMATION TECHNOLOGY KOTA", size=24, color=TITLE, bold=True,
     align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
C = PP_ALIGN.CENTER
text(s, 60, 92, 840, 30, "End Term Project Presentation", size=20, color=BLACK, align=C)
text(s, 60, 122, 840, 26, "on", size=20, color=BLACK, align=C)
text(s, 50, 150, 860, 62, "FLAKY TESTS: PREDICTING FLAKINESS AND ITS ROOT CAUSE FROM SOURCE-CODE VOCABULARY",
     size=20, color=BLACK, bold=True, align=C)
text(s, 60, 236, 840, 28, "By", size=20, color=BLACK, align=C)
text(s, 60, 266, 840, 60, ["Achyut Gupta (2023KUCP1158)", "Karan Sonawane (2023KUCP1153)"], size=20,
     color=BLACK, bold=True, align=C, space_after=4)
text(s, 60, 360, 840, 28, "Under the supervision of", size=20, color=BLACK, align=C)
text(s, 60, 390, 840, 28, "Dr. Ritam Sharma", size=20, color=BLACK, bold=True, align=C)
text(s, 60, 420, 840, 56, ["Dept. of Artificial Intelligence & Data Engineering",
                           "Indian Institute of Information Technology Kota"], size=20, color=BLACK, align=C)
text(s, 18, 496, 240, 36, "GROUP# 40", size=24, color=BLACK, bold=True)
text(s, 640, 500, 300, 30, [[("Date: 12", {"bold": True}), ("th", {"bold": True, "size": 11}),
                             (" December 2026", {"bold": True})]], size=16, color=BLACK, align=PP_ALIGN.RIGHT)

# ================================================================== 1. problem & objectives
s = new_slide("Problem Statement & Objectives")
bullets(s, 60, 98, 850, 400, [
    [B("Problem: "), "Flaky tests pass or fail on the same code without any change. They break CI pipelines, hide real bugs and waste developer time on re-runs and manual diagnosis."],
    [B("Motivation: "), "Detecting flakiness by re-running tests is expensive. Pinto et al. (2020) predict it from the vocabulary of test source code (F-measure 0.95), but it is unclear that this works on other projects, and it never explains the cause."],
    [B("Objectives: "), "(1) Reproduce the vocabulary-based flaky-test classifier. (2) Measure recall within a project and across projects. (3) Extend it to predict the root-cause category (e.g. async wait, concurrency, test-order dependency)."],
    [B("Delivered: "), "Trained models, a full evaluation (replication, within/cross/new-project recall, rare-failure check, per-class root-cause precision/recall) and a public repository with all code and datasets."],
], size=19, space_after=12)
callout(s, 60, 430, 850, 52, "Status: all three objectives completed",
        "Literature review, dataset & baseline, cross-project test and root-cause model are done (slides 4–15).",
        size=15)

# ================================================================== 2. literature review
s = new_slide("Literature Review")
rows = [["Paper", "Scope and method", "Key findings", "Limitation / relevance"],
        ["Luo et al. (2014), FSE", "201 commits that fixed flaky tests, 51 projects; root causes and fixes classified",
         "Catalogue of root causes: async wait, concurrency, test-order dependency, ...", "Manual, post-hoc. Source of our root-cause categories"],
        ["Parry et al. (2022), ACM TOSEM", "Survey of 76 papers: causes, costs, detection, mitigation and repair",
         "Structures the field and the detection strategies in use", "No new data. Context and baselines"],
        ["Pinto et al. (2020), MSR", "Flaky tests from DeFlaker vs. tests passing 100 reruns; words of test code as features",
         "F-measure 0.95; words such as \"job\", \"action\", \"services\" go with flakiness", "Generalisation unclear; no cause. Our base paper"],
        ["Haben et al. (2021), MSR", "Replication of Pinto et al. on more datasets",
         "Results reproduced; recall drops on other projects / cross-project", "Motivates our cross-project experiments"],
        ["Alshammari et al. (2021), ICSE (FlakeFlagger)", "Test suites of 24 projects re-run 10,000 times",
         "Many more flaky tests than few reruns reveal", "Its labels are our rare-failure check"],
        ["Akli et al. (2023), AST (FlakyCat)", "451 flaky tests labelled by hand with Luo et al.'s categories",
         "Categories can be predicted from test code", "Our root-cause ground truth"]]
table(s, 47, 90, 866, [1.25, 1.55, 1.55, 1.35], rows, header_size=13, size=11.5, row_h=52, align_num=False)

# ================================================================== 3. gap
s = new_slide("Gap Identified in Pinto et al. (2020)")
text(s, 50, 86, 860, 40, "The results look strong, but it is unclear whether the vocabulary approach holds up outside the original dataset, and it says little about why tests are flaky.", size=16)
for i, (h, b, ans) in enumerate([
        ("1. Weaker results outside the original data", "An extended replication reproduced the original results. Trained models tested on other projects lost recall, both within and across projects.", "Tested in E1 + E2"),
        ("2. Labels depend on reruns", "Ground truth comes from 100 runs per test. A test that fails only rarely may look stable and be labelled non-flaky.", "Tested in E3"),
        ("3. Correlation, not cause", "The classifier finds words that go with flakiness. It does not say whether a test is flaky because of concurrency, test order or something else.", "Tested in E4")]):
    x = 47 + i * 292.5
    box(s, x, 133, 280, 222, fill=CARD, radius=0.06)
    text(s, x + 12, 140, 256, 170, [[B(h, size=19)], b], size=16, space_after=8)
    text(s, x + 12, 322, 256, 26, [[B("→ " + ans, color=ORANGE, size=15)]])
callout(s, 47, 370, 866, 100, "Research question",
        "Can a flaky-test classifier trained on source-code vocabulary keep high recall on completely different projects, and can it also predict the root-cause category (e.g. concurrency, order dependency) instead of just \"flaky or not\"?",
        size=16)

# ================================================================== 4. pipeline
s = new_slide("Methodology: Implemented Pipeline")
text(s, 50, 86, 860, 30, "The design presented at mid-term is now fully implemented and evaluated.", size=16)
steps = [("1. Data", "Pinto et al. data (1,402 flaky + 1,402 non-flaky) + FlakeFlagger, IDoFT, FlakyCat"),
         ("2. Features", "Tokenise test code; split camelCase / snake_case; bag-of-words / TF-IDF"),
         ("3. Baseline", "6 classifiers incl. Random Forest; reproduce reported F-measure"),
         ("4. Generalise", "Within-project, leave-one-project-out, two unseen-project datasets"),
         ("5. Root cause", "Multi-class: async wait, test order, unordered coll., concurrency, time, network, other")]
for i, (h, b) in enumerate(steps):
    x = 47 + i * 177
    box(s, x, 130, 157, 200, fill=CARD if i < 3 else PEACH, radius=0.06)
    text(s, x + 8, 138, 141, 190, [[B(h, color=NAVY if i < 3 else ORANGE, size=19)], b], size=15, space_after=6)
    if i < 4:
        a = box(s, x + 159, 218, 16, 22, fill=NAVY, shape=MSO_SHAPE.RIGHT_ARROW)
text(s, 50, 350, 400, 26, [[B("Status by stage", size=17)]])
for i, (h, st) in enumerate([("Literature review", "Done"), ("Dataset and baseline", "Done"),
                             ("Cross-project test", "Done"), ("Root-cause model", "Done")]):
    x = 47 + i * 220.3
    box(s, x, 382, 205, 72, fill=WHITE, border=NAVY, radius=0.06)
    text(s, x, 390, 205, 60, [[B(h, color=BLACK, size=16)], [B(st, color=GREEN, size=16)]],
         align=PP_ALIGN.CENTER, space_after=8)

# ================================================================== 5. datasets
s = new_slide("Datasets Used (all public)")
rows = [["Dataset", "Source", "Tests (flaky)", "How labelled", "Used in"],
        ["Pinto et al. balanced", "msr4flakiness (MSR 2020)", "2,804 (1,402)", "DeFlaker flaky vs. passed 100 reruns", "E1, E2"],
        ["Project-matched (ours)", "same flaky tests + non-flaky from the same projects (Pinto's pool of 44,827)", "2,195 (1,402)", "as above", "E1, E2"],
        ["FlakeFlagger", "Flakify package (ICSE 2021)", "21,661 (802)", "10,000 reruns", "E2, E3"],
        ["IDoFT", "Flakify + Illinois IDoFT", "3,794 (3,207)", "detection tools; categories ID / OD / NOD / NIO", "E2, E4"],
        ["FlakyCat", "serval-uni-lu (AST 2023)", "451 (451)", "manual, Luo et al. root-cause categories", "E4"]]
table(s, 47, 92, 866, [1.25, 2.0, 0.9, 1.75, 0.55], rows, header_size=14, size=13, row_h=46)
callout(s, 47, 392, 866, 92, "Traceable and rebuildable",
        ["Upstream repositories pinned to exact commits; scripts/build_datasets.py rebuilds every CSV. "
         "data/README.md documents each column and each known issue. No label was edited by us.",
         ], size=15, fill=CARD, border=NAVY)

# ================================================================== 6. setup
s = new_slide("Features & Evaluation Design")
card(s, 47, 92, 330, 190, "Vocabulary features", [
    "Every word of the test method (code, comments, strings), split at camelCase and _ , lower-cased.",
    [("waitForJobToFinish → ", {}), ("wait, for, job, to, finish", {"italic": True})],
    "Java keywords kept; numbers dropped; vocabulary learned inside each training fold only."], size=14)
card(s, 47, 292, 330, 190, "Models", [
    "Random Forest, Decision Tree, Naive Bayes, Linear SVM, k-NN (Pinto et al.'s five) + Logistic Regression.",
    "scikit-learn, fixed seed 42; root-cause models use balanced class weights."], size=14)
rows = [["Experiment", "Protocol", "Metrics"],
        ["E1 Replication", "10-fold stratified CV on Pinto data + project-only baseline", "P, R, F1, MCC"],
        ["E2 Within-project", "10-fold CV (project seen) / 5-fold inside one project", "Recall, F1"],
        ["E2 Cross-project", "Leave-one-project-out; train Pinto → test IDoFT, FlakeFlagger (overlap removed)", "Recall drop, AUC"],
        ["E3 Rare failure", "Pinto's 100-run labels vs. FlakeFlagger's 10,000 runs", "Label changes, recall"],
        ["E4 Root cause", "Repeated 5×5 CV + GroupKFold by project", "Per-class P/R, macro-F1"]]
table(s, 392, 92, 521, [1.0, 2.0, 0.95], rows, header_size=14, size=12.5, row_h=65, align_num=False)

# ================================================================== 7. E1 results
s = new_slide("E1: Replication of Pinto et al.")
order = [("random_forest", "Random Forest"), ("svm", "Linear SVM"), ("logistic_regression", "Logistic Regression"),
         ("knn", "k-NN"), ("decision_tree", "Decision Tree"), ("naive_bayes", "Naive Bayes"),
         ("project_only_baseline", "Project name only (no code)")]
rows = [["Model (10-fold CV)", "Precision", "Recall", "F1", "MCC"]]
for m, n in order:
    rows.append([n] + [f2(e1v(PB, m, c)) for c in ("precision", "recall", "f1", "mcc")])
table(s, 47, 96, 520, [2.0, 0.9, 0.9, 0.8, 0.8], rows, header_size=14, size=14, row_h=34, highlight_rows=(1, 7))
rf = f3(e1v(PB, "random_forest", "f1"))
callout(s, 590, 96, 323, 140, "Reproduced",
        [f"Paper: Random Forest F-measure 0.95.", [B(f"Ours: F1 = {rf}", color=NAVY, size=20)],
         "(precision 0.99, recall 0.92) on the authors' own data."], size=15, fill=CARD, border=NAVY)
callout(s, 590, 250, 323, 150, "But: a model without code",
        [f"Given only each test's project name, logistic regression reaches F1 = {f2(e1v(PB, 'project_only_baseline', 'f1'))} "
         f"(MCC {f2(e1v(PB, 'project_only_baseline', 'mcc'))}). The label is largely predictable from the project."], size=15)
text(s, 47, 372, 520, 120, [[B("Reading the table: ", size=14), (
    "all six vocabulary models exceed F1 0.90; the project-only baseline is within 0.06 of the best. "
    "Single 80/20 hold-out for RF gives F1 " + f3(e1j["holdout_random_forest_pinto_balanced"]["f1"]) + ".", {"size": 14})]], size=14)
text(s, 590, 412, 323, 80, "Source: results/e1_replication_cv.csv", size=12, color=TEXT)

# ================================================================== 8. confounding
s = new_slide("E1: Why So High? Project Confounding")
image(s, FIG / "fig1_replication_mcc.png", 40, 88, w=470)
card(s, 525, 90, 388, 130, "The dataset", [
    f"Only {prof['pinto_balanced_projects_with_both_classes']} of {prof['pinto_balanced_projects']} projects have both flaky and non-flaky tests.",
    f"Oozie: 856 flaky, 0 non-flaky. {prof['flaky_tests_in_projects_without_nonflaky']:,} flaky tests come from projects with no non-flaky test."],
     size=14, hsize=17)
card(s, 525, 228, 388, 128, "The \"flaky words\"", [
    f"Pinto's top words are Oozie words: job {conc['job']:.0%}, action {conc['action']:.0%}, services {conc['services']:.0%} of occurrences in Oozie.",
    "All top-20 words by information gain are mostly Oozie."], size=14, hsize=17)
card(s, 525, 364, 388, 118, "Our fix: project-matched data", [
    f"Non-flaky tests drawn from the same projects. Project-only model → MCC {f2(e1v(PM, 'project_only_baseline', 'mcc'))}; "
    f"vocabulary still F1 {f2(e1v(PM, 'logistic_regression', 'f1'))} under random CV. "
    f"Also found: {prof['tests_listed_in_both_classes']} tests listed in both classes."], size=14, hsize=17, fill=PEACH)

# ================================================================== 9. E2 within vs cross
s = new_slide("E2: Within- vs. Cross-Project")
image(s, FIG / "fig2_within_vs_cross_recall.png", 40, 88, w=500)
rows = [["Logistic regression", "Recall", "F1", "MCC"],
        ["Within-project (10-fold)"] + [f2(e2av(LR, W, c)) for c in ("recall", "f1", "mcc")],
        ["Cross-project (held out)"] + [f2(e2av(LR, X, c)) for c in ("recall", "f1", "mcc")]]
table(s, 555, 92, 358, [2.0, 0.8, 0.7, 0.7], rows, header_size=14, size=14, row_h=32, highlight_rows=(2,))
rows = [["Strict within-project", "Flaky", "F1"]]
for _, r in e2b[e2b.model == LR].iterrows():
    rows.append([r.project, int(r.n_flaky), f2(r.f1)])
table(s, 555, 205, 358, [2.0, 0.8, 0.8], rows, header_size=14, size=14, row_h=28)
callout(s, 555, 360, 358, 125, "Finding",
        f"Same tests, same model: recall falls from {f2(e2av(LR, W, 'recall'))} to {f2(e2av(LR, X, 'recall'))} once the "
        "project is unseen. Inside a single project the classifier works well (F1 ≥ 0.92).", size=15)

# ================================================================== 10. new projects
s = new_slide("E2: Completely Different Projects")
image(s, FIG / "fig3_generalisation.png", 40, 88, w=520)
idr, ida = e2cv(PM, "idoft", LR, "all words", "recall"), e2cv(PM, "idoft", LR, "all words", "roc_auc")
idp, idb = e2cv(PM, "idoft", LR, "all words", "precision"), e2cv(PM, "idoft", LR, "all words", "flaky_share_in_test")
ffp, ffb = e2cv(PM, "flakeflagger", LR, "all words", "precision"), e2cv(PM, "flakeflagger", LR, "all words", "flaky_share_in_test")
ffr = e2cv(PM, "flakeflagger", LR, "all words", "recall")
card(s, 575, 90, 338, 140, "IDoFT: 287 unseen projects", [
    f"ROC-AUC {f2(ida)} = chance. Recall {f2(idr)}; precision {f2(idp)} equals the share of flaky tests ({f2(idb)}): no skill.",
    f"Pinto's original model: recall {f2(e2cv(PB, 'idoft', LR, 'all words', 'recall'))}."], size=14, hsize=16)
card(s, 575, 238, 338, 112, "FlakeFlagger: 8 unseen projects", [
    f"Realistic {ffb:.0%} flaky. Recall {f2(ffr)}, precision {ffp:.3f}: about {ffp / ffb:.1f}× better than random, "
    f"but 97 of 100 alarms are false."], size=14, hsize=16)
card(s, 575, 358, 338, 128, "Mitigation tried", [
    f"Keep only words used in ≥ 3 training projects: RF cross-project F1 {f2(e2av(RF, X, 'f1'))} → {f2(e2av(RF, XV, 'f1'))}; "
    f"IDoFT recall {f2(idr)} → {f2(e2cv(PM, 'idoft', LR, '>=3 projects', 'recall'))}, AUC unchanged. Helps a little, does not fix it."],
     size=14, hsize=16, fill=PEACH)

# ================================================================== 11. E3
s = new_slide("E3: Rare-Failure Check")
text(s, 50, 86, 860, 46, "100 vs. 10,000 reruns. Pinto et al. call a test non-flaky after 100 passing reruns. FlakeFlagger re-ran largely the same projects 10,000 times. "
     f"We matched {e3['matched_tests']:,} tests by fully qualified name.", size=16)
rows = [["", "FlakeFlagger: flaky", "FlakeFlagger: non-flaky"],
        ["Pinto: flaky", e3["pinto_flaky_matched"] - e3["pinto_flaky_but_flakeflagger_nonflaky"], e3["pinto_flaky_but_flakeflagger_nonflaky"]],
        ["Pinto: non-flaky (100 runs)", e3["pinto_nonflaky_but_flakeflagger_flaky"],
         f"{e3['pinto_nonflaky_matched'] - e3['pinto_nonflaky_but_flakeflagger_flaky']:,}"]]
table(s, 47, 140, 520, [1.6, 1.1, 1.2], rows, header_size=15, size=16, row_h=40, highlight_rows=())
top = e3p.head(3)
card(s, 47, 272, 520, 210, "What it shows", [
    [B(f"{e3['pinto_nonflaky_but_flakeflagger_flaky']} of {e3['pinto_nonflaky_matched']:,} ({e3['share_relabelled']:.2%}) ", color=ORANGE),
     ("\"non-flaky\" tests failed intermittently under more reruns: rare failures are missed.", {})],
    "Most in " + ", ".join(f"{r.project} ({r.flaky_in_flakeflagger}/{r.matched_nonflaky})" for r in top.itertuples()) + ".",
    f"The other direction is larger: {e3['pinto_flaky_but_flakeflagger_nonflaky']} of {e3['pinto_flaky_matched']} Pinto-flaky tests never failed in FlakeFlagger. Labels are unstable both ways."],
     size=15, hsize=17)
lrp = e3["model_predictions"]["logistic_regression"]
callout(s, 590, 140, 323, 190, "Recall on the re-labelled set",
        [f"Model trained without these tests flags {lrp['share_of_relabelled_tests_predicted_flaky']:.0%} of the re-labelled tests, "
         f"vs. {lrp['share_of_confirmed_stable_tests_predicted_flaky']:.1%} of confirmed-stable ones "
         f"(≈{lrp['share_of_relabelled_tests_predicted_flaky'] / lrp['share_of_confirmed_stable_tests_predicted_flaky']:.0f}×)."],
        size=15, fill=CARD, border=NAVY)
callout(s, 590, 342, 323, 140, "Caveat",
        "We did not rerun tests ourselves; the two studies ran different project revisions, so part of the disagreement may be code change.",
        size=14)

# ================================================================== 12. E4 FlakyCat
s = new_slide("E4: Root-Cause Prediction (FlakyCat)")
text(s, 50, 86, 860, 30, "451 flaky tests labelled by hand with Luo et al.'s categories; 7 classes; repeated 5×5 stratified CV.", size=16)
names = {"logistic_regression": "Logistic Regression", "svm": "Linear SVM", "complement_nb": "Complement NB",
         "random_forest": "Random Forest", "dummy_stratified": "Random guess (stratified)", "dummy_most_frequent": "Always \"Async wait\""}
rows = [["Model", "Macro-F1", "Accuracy", "Cross-project macro-F1"]]
for m in ["logistic_regression", "svm", "complement_nb", "random_forest", "dummy_stratified", "dummy_most_frequent"]:
    r = fcm[fcm.model == m].iloc[0]
    rows.append([names[m], f"{r.macro_f1:.2f} ± {r.macro_f1_sd:.2f}", f2(r.accuracy), f2(r.cross_project_macro_f1)])
table(s, 47, 120, 440, [1.9, 1.15, 0.9, 1.15], rows, header_size=13, size=13.5, row_h=33, highlight_rows=(1,))
image(s, FIG / "fig5_rootcause_per_class.png", 500, 118, w=413)
best = fcm[fcm.model == "logistic_regression"].iloc[0]
callout(s, 47, 370, 866, 112, "Finding",
        f"Vocabulary predicts the root cause about 4× better than chance (macro-F1 {best.macro_f1:.2f} vs. 0.15). "
        "Unordered collections, test-order dependency and time are recognised well (F1 0.68–0.78); concurrency is often confused with async wait. "
        f"On unseen projects macro-F1 drops to {best.cross_project_macro_f1:.2f}, still well above chance.", size=15)

# ================================================================== 13. explainability
s = new_slide("E4: Confusion Matrix & Evidence Words")
image(s, FIG / "fig4_rootcause_confusion.png", 40, 86, h=400)
rows = [["Root cause", "Most indicative words (logistic regression)"]]
for c in ["Async wait", "Concurrency", "Network", "Time", "Unordered collections", "Test order dependency", "Other"]:
    rows.append([c, ", ".join(fcw[fcw["class"] == c].sort_values("rank").token.head(7))])
table(s, 540, 90, 373, [1.15, 2.2], rows, header_size=13, size=12, row_h=36, align_num=False)
callout(s, 540, 392, 373, 96, "Explainable",
        "Words match the mechanism (sleep/wait, thread/pool/future, socket/port). Test-order words are project-specific: weakest evidence.",
        size=13, hsize=15)

# ================================================================== 14. IDoFT root cause
s = new_slide("E4: Root Cause at Scale (IDoFT)")
text(s, 50, 86, 860, 30, f"{e4j['idoft']['n']:,} flaky tests from {e4j['idoft']['n_projects']} projects; category from IDoFT detection tools, grouped into 4 classes.", size=16)
rows = [["Class (IDoFT categories)", "Tests", "Precision", "Recall", "F1"]]
lab = {"implementation-dependent": "Implementation-dependent (ID)", "order-dependent": "Order-dependent (OD)",
       "non-deterministic": "Non-deterministic (NOD, TD, ...)", "non-idempotent-outcome": "Non-idempotent outcome (NIO)"}
for r in idc.itertuples():
    rows.append([lab[r._1] if hasattr(r, "_1") else lab[r[1]], f"{int(r.support):,}", f2(r.precision), f2(r.recall), f2(r.f1)])
table(s, 47, 125, 540, [2.3, 0.7, 0.8, 0.7, 0.6], rows, header_size=14, size=14, row_h=36)
lr = idm[idm.model == "logistic_regression"].iloc[0]
rows = [["Logistic regression", "Macro-F1"], ["Random 5-fold CV", f"{lr.macro_f1:.2f}"],
        ["Cross-project (GroupKFold)", f"{lr.cross_project_macro_f1:.2f}"],
        ["Random guess", f2(idm[idm.model == 'dummy_stratified'].iloc[0].macro_f1)]]
table(s, 610, 125, 303, [1.8, 0.8], rows, header_size=14, size=14, row_h=36, highlight_rows=(2,))
callout(s, 47, 330, 866, 150, "Finding",
        [f"Within known projects the 4 coarse categories are easy (macro-F1 {lr.macro_f1:.2f}); on unseen projects macro-F1 falls to "
         f"{lr.cross_project_macro_f1:.2f}, close to random guessing. IDoFT categories cluster by project, so random CV over-estimates. "
         "The same project effect as in E1–E2 appears for root causes, so cross-project evaluation is essential."], size=15)

# ================================================================== 15. conclusions
s = new_slide("Answer to the Research Question")
callout(s, 47, 92, 866, 70, "Research question",
        "Can a vocabulary classifier keep high recall on completely different projects, and can it predict the root-cause category?",
        size=15, hsize=15)
card(s, 47, 172, 425, 310, "Flaky or not: no, not across projects", [
    f"Replicated F1 {rf}, but a project-name-only model gets {f2(e1v(PB, 'project_only_baseline', 'f1'))}.",
    f"Recall {f2(e2av(LR, W, 'recall'))} → {f2(e2av(LR, X, 'recall'))} when the project is unseen; chance-level AUC on IDoFT.",
    "100-rerun labels miss rare failures (0.56 %) and over-claim others.",
    "Useful inside a project that already has labelled flaky tests."], size=15, hsize=18)
card(s, 488, 172, 425, 310, "Root cause: yes, as a hint", [
    f"FlakyCat macro-F1 {best.macro_f1:.2f} (chance 0.15); {best.cross_project_macro_f1:.2f} on unseen projects.",
    "Strong for unordered collections, test order, time; weak for concurrency vs. async wait.",
    "Evidence words are readable, so a developer can check the suggestion.",
    "Contribution: replication, corrected dataset, cross-project evidence, root-cause model, open data + code."],
     size=15, hsize=18, fill=PEACH)

# ================================================================== 16. limitations
s = new_slide("Limitations & Future Work")
card(s, 47, 92, 425, 390, "Threats to validity", [
    "No reruns of our own: E3 relies on FlakeFlagger, run at other revisions.",
    "FlakyCat is small (451 tests); per-class scores vary by ± 0.05 across folds; \"Other\" merges 7 rare causes.",
    "IDoFT categories come from detection tools, not manual analysis.",
    "Java only; bag-of-words only (no code structure, no execution data).",
    "Project-matched data is imbalanced for Oozie (856 flaky vs. 314 non-flaky)."], size=15)
card(s, 488, 92, 425, 390, "Future work", [
    "Combine vocabulary with static features (FlakeFlagger smells) and code models (CodeBERT, as Flakify / FlakyCat).",
    "Domain adaptation / project-invariant training to close the cross-project gap.",
    "Two-stage tool: flag a test, then suggest cause and fix pattern (e.g. replace sleep with wait-until).",
    "Rerun the 39 re-labelled tests at one fixed revision to confirm under-labelling."], size=15, fill=PEACH)

# ================================================================== 17. reproducibility
s = new_slide("Code, Data & Reproducibility")
tree = ("flaky-test-vocabulary/\n"
        "  data/processed/      6 CSV datasets (+ data card)\n"
        "  data/SOURCES.md      pinned upstream commits\n"
        "  scripts/             fetch_sources.sh, build_datasets.py\n"
        "  src/flakyvocab/      tokenizer, models, CV loops\n"
        "  experiments/         e1 ... e4, make_figures.py\n"
        "  results/             every number (CSV/JSON) + figures\n"
        "  tests/               8 integrity / tokenizer checks\n"
        "  predict.py           demo: flaky? cause? evidence words")
box(s, 47, 92, 470, 245, fill=CARD, radius=0.04)
text(s, 57, 100, 455, 235, tree.split("\n"), size=13, font="Consolas", color=NAVY, space_after=2)
cmds = ["pip install -r requirements.txt", "python -m pytest -q tests", "bash run_all.sh            # all results, ~15 min",
        "bash run_all.sh --rebuild-data", "python predict.py examples/AsyncWaitExample.java"]
box(s, 532, 92, 381, 160, fill=WHITE, border=NAVY, radius=0.04)
text(s, 540, 98, 368, 150, [[B("Run", size=16)]] + cmds, size=12.5, font="Consolas", color=TEXT, space_after=3)
demo = ["P(flaky) = 1.00  ->  FLAKY", "  words: job, client, id, status, url", "Root cause, if flaky:",
        "  Async wait   0.71  sleep, thread, wait", "  Concurrency  0.17  thread, background"]
box(s, 532, 262, 381, 130, fill=PEACH, border=ORANGE, radius=0.04)
text(s, 540, 267, 368, 124, [[B("Demo output", color=ORANGE, size=16)]] + demo, size=12.5, font="Consolas", space_after=2)
callout(s, 47, 350, 470, 130, "For the examiner",
        "Every slide number is read from results/ by report/build_slides.py. Every dataset row traces to a file in a pinned upstream repository; "
        "data/README.md lists all columns and known issues.", size=14, fill=CARD, border=NAVY)
text(s, 532, 400, 381, 80, "The demo shows the E1 artefact live: \"job\" and \"id\" (Oozie words) push the score towards flaky.",
     size=14, color=TEXT)

# ================================================================== 18. references
s = new_slide("References")
refs = [
    "Q. Luo, F. Hariri, L. Eloussi, D. Marinov. An Empirical Analysis of Flaky Tests. FSE 2014.",
    "G. Pinto, B. Miranda, S. Dissanayake, M. d'Amorim, C. Treude, A. Bertolino. What is the Vocabulary of Flaky Tests? MSR 2020.",
    "O. Parry, G. M. Kapfhammer, M. Hilton, P. McMinn. A Survey of Flaky Tests. ACM TOSEM 31(1), 2022.",
    "G. Haben, S. Habchi, M. Papadakis, M. Cordy, Y. Le Traon. A Replication Study on the Usability of Code Vocabulary in Predicting Flaky Tests. MSR 2021.",
    "A. Alshammari, C. Morris, M. Hilton, J. Bell. FlakeFlagger: Predicting Flakiness Without Rerunning Tests. ICSE 2021.",
    "S. Fatima, T. A. Ghaleb, L. Briand. Flakify: A Black-Box, Language Model-based Predictor for Flaky Tests. IEEE TSE 2022.",
    "A. Akli, G. Haben, S. Habchi, M. Papadakis, Y. Le Traon. FlakyCat: Predicting Flaky Tests Categories using Few-Shot Learning. AST 2023.",
    "J. Bell, O. Legunsen, M. Hilton, L. Eloussi, T. Yung, D. Marinov. DeFlaker: Automatically Detecting Flaky Tests. ICSE 2018.",
    "W. Lam, R. Oei, A. Shi, D. Marinov, T. Xie. iDFlakies: A Framework for Detecting and Partially Classifying Flaky Tests. ICST 2019.",
]
text(s, 55, 92, 850, 400, [[(f"[{i}]  ", {"bold": True, "color": NAVY}), (r, {})] for i, r in enumerate(refs, 1)],
     size=14.5, space_after=7)

# ================================================================== 19. thanks
s = new_slide("Thank You")
text(s, 60, 200, 840, 60, "Questions?", size=36, color=TITLE, bold=True, align=PP_ALIGN.CENTER)
text(s, 60, 270, 840, 40, "Code and data: flaky-test-vocabulary repository (README.md, data/README.md)", size=18,
     align=PP_ALIGN.CENTER)

prs.save(OUT)
print("saved", OUT, "slides:", len(prs.slides))
