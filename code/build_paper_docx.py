"""Fill the SSAC template with the paper. Usage (from repo root): unzip docs/SSAC_Paper_Template.docx into a fresh folder, then python3 code/build_paper_docx.py <unpacked_dir> figures docs/SSAC27_full_paper_draft.docx"""
import re, sys, os, shutil, html, zipfile

U, FIG, OUT = sys.argv[1], sys.argv[2], sys.argv[3]

# ---------------------------------------------------------------- primitives
CAM = '<w:rFonts w:ascii="Cambria" w:hAnsi="Cambria"/>'
FOOTNOTES = []          # list of footnote texts; ids start at 1


def esc(t):
    return html.escape(t, quote=False)


def runs(text, sz=22, base=""):
    """**bold**, *italic*, [[fn:text]] footnote."""
    out = []
    for tok in re.split(r"(\*\*.+?\*\*|\*.+?\*|\[\[fn:.+?\]\])", text):
        if not tok:
            continue
        if tok.startswith("[[fn:"):
            FOOTNOTES.append(tok[5:-2])
            out.append(f'<w:r><w:rPr><w:rStyle w:val="FootnoteReference"/>{CAM}<w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/></w:rPr>'
                       f'<w:footnoteReference w:id="{len(FOOTNOTES)}"/></w:r>')
            continue
        fmt = base
        if tok.startswith("**"):
            tok, fmt = tok[2:-2], fmt + "<w:b/>"
        elif tok.startswith("*"):
            tok, fmt = tok[1:-1], fmt + "<w:i/>"
        out.append(f'<w:r><w:rPr>{CAM}{fmt}<w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/></w:rPr>'
                   f'<w:t xml:space="preserve">{esc(tok)}</w:t></w:r>')
    return "".join(out)


def P(text, after=220, jc=None, sz=22, keep=False, base="", before=0):
    j = f'<w:jc w:val="{jc}"/>' if jc else ""
    k = "<w:keepNext/>" if keep else ""
    return (f'<w:p><w:pPr>{k}<w:spacing w:before="{before}" w:after="{after}"/>{j}<w:rPr>{CAM}<w:sz w:val="{sz}"/></w:rPr></w:pPr>'
            f'{runs(text, sz, base)}</w:p>')


def H1(text):
    return ('<w:p><w:pPr><w:pStyle w:val="ListParagraph"/><w:keepNext/><w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr>'
            f'<w:spacing w:before="120" w:after="160"/><w:rPr>{CAM}<w:b/><w:sz w:val="32"/></w:rPr></w:pPr>'
            f'<w:r><w:rPr>{CAM}<w:b/><w:sz w:val="32"/><w:szCs w:val="32"/></w:rPr><w:t>{esc(text)}</w:t></w:r></w:p>')


def H2(text):
    return ('<w:p><w:pPr><w:pStyle w:val="ListParagraph"/><w:keepNext/><w:numPr><w:ilvl w:val="1"/><w:numId w:val="1"/></w:numPr>'
            f'<w:spacing w:before="60" w:after="120"/><w:ind w:left="450"/><w:rPr>{CAM}<w:b/></w:rPr></w:pPr>'
            f'<w:r><w:rPr>{CAM}<w:b/></w:rPr><w:t>{esc(text)}</w:t></w:r></w:p>')


def HU(text, before=120):
    return (f'<w:p><w:pPr><w:keepNext/><w:spacing w:before="{before}" w:after="160"/><w:rPr>{CAM}<w:b/><w:sz w:val="28"/></w:rPr></w:pPr>'
            f'<w:r><w:rPr>{CAM}<w:b/><w:sz w:val="28"/><w:szCs w:val="28"/></w:rPr><w:t>{esc(text)}</w:t></w:r></w:p>')


IMGS = []


def FIGURE(fname, w_px, h_px, caption):
    IMGS.append(fname)
    n = len(IMGS)
    rid = f"rIdFig{n}"
    cx = int(6.5 * 914400)
    cy = int(cx * h_px / w_px)
    pic = (f'<w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/>'
           f'<wp:docPr id="{100 + n}" name="Figure {n}"/>'
           '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
           '<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
           '<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
           f'<pic:nvPicPr><pic:cNvPr id="{100 + n}" name="{fname}"/><pic:cNvPicPr/></pic:nvPicPr>'
           f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
           f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>'
           '</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing>')
    return (f'<w:p><w:pPr><w:keepNext/><w:spacing w:before="120" w:after="60"/><w:jc w:val="center"/></w:pPr><w:r>{pic}</w:r></w:p>'
            + P(caption, after=240, sz=20))


def TABLE(rows, widths, caption, note=None, align=None):
    """rows[0] is the header. widths in DXA. align: list of 'left'/'center' per column."""
    align = align or (["left"] + ["center"] * (len(widths) - 1))
    tw = sum(widths)
    rule = '<w:{s} w:val="single" w:sz="8" w:space="0" w:color="000000"/>'
    out = [P(caption, after=80, sz=20, keep=True),
           f'<w:tbl><w:tblPr><w:tblW w:w="{tw}" w:type="dxa"/><w:jc w:val="center"/>'
           '<w:tblBorders>' + rule.format(s="top") + rule.format(s="bottom") + '</w:tblBorders>'
           '<w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="80" w:type="dxa"/><w:right w:w="80" w:type="dxa"/></w:tblCellMar>'
           '<w:tblLook w:val="0000"/></w:tblPr><w:tblGrid>' + "".join(f'<w:gridCol w:w="{w}"/>' for w in widths) + '</w:tblGrid>']
    for i, row in enumerate(rows):
        hdr = i == 0
        cells = []
        for j, (txt, w) in enumerate(zip(row, widths)):
            bd = f'<w:tcBorders>{rule.format(s="bottom")}</w:tcBorders>' if hdr else ""
            text = f"**{txt}**" if hdr and txt else txt
            cells.append(f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>{bd}<w:vAlign w:val="bottom"/></w:tcPr>'
                         f'<w:p><w:pPr><w:spacing w:before="20" w:after="20"/><w:jc w:val="{align[j]}"/></w:pPr>{runs(text, 19)}</w:p></w:tc>')
        trpr = '<w:trPr><w:cantSplit/><w:tblHeader/></w:trPr>' if hdr else '<w:trPr><w:cantSplit/></w:trPr>'
        out.append(f"<w:tr>{trpr}{''.join(cells)}</w:tr>")
    out.append("</w:tbl>")
    out.append(P(note, after=240, sz=18, before=60) if note else P("", after=120))
    return "".join(out)


def EQ(omml, num):
    """Borderless three-cell table like the SSAC template: spacer | centred equation | number."""
    cell = lambda w, inner, jc: (f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/><w:vAlign w:val="center"/></w:tcPr>'
                                 f'<w:p><w:pPr><w:spacing w:before="60" w:after="60"/><w:jc w:val="{jc}"/></w:pPr>{inner}</w:p></w:tc>')
    num_run = f'<w:r><w:rPr>{CAM}<w:sz w:val="22"/></w:rPr><w:t>({num})</w:t></w:r>'
    return ('<w:tbl><w:tblPr><w:tblW w:w="9360" w:type="dxa"/><w:tblLayout w:type="fixed"/><w:tblLook w:val="0000"/></w:tblPr>'
            '<w:tblGrid><w:gridCol w:w="720"/><w:gridCol w:w="7920"/><w:gridCol w:w="720"/></w:tblGrid><w:tr>'
            + cell(720, "", "left") + cell(7920, f"<m:oMathPara><m:oMath>{omml}</m:oMath></m:oMathPara>", "center")
            + cell(720, num_run, "right") + '</w:tr></w:tbl>' + P("", after=60))


def mr(t, plain=False):
    sty = '<m:rPr><m:sty m:val="p"/></m:rPr>' if plain else ""
    return f'<m:r>{sty}<w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/></w:rPr><m:t xml:space="preserve">{esc(t)}</m:t></m:r>'


def msub(base, sub):
    return f"<m:sSub><m:e>{base}</m:e><m:sub>{sub}</m:sub></m:sSub>"


# ---------------------------------------------------------------- content
B = []
B.append(P("**The Pool Shrank, the Pipeline Didn't: Elite Recruits and the NBA in the First NIL Era**", after=200, jc="center", sz=36))
B.append(P("Basketball", after=0, jc="center", sz=28))
B.append(P("Paper ID 55", after=360, jc="center", sz=28))

B.append(HU("Abstract", before=0))
B.append(P(
    "Early-entry candidates for the NBA draft fell from a 2016–19 average of 203 to 71 in 2026, and the drop is widely credited to "
    "name, image and likeness (NIL) compensation, which began in July 2021. We ask a narrower question: did the first recruiting class "
    "to spend its whole college career under NIL reach the NBA at a different rate than the classes before it? We follow the 247Sports "
    "Composite top 150 for the 2018 to 2021 high school classes (n = 600) and record whether and when each recruit played an NBA "
    "regular-season game, giving every class the same five-season window. The 2021 class reached the NBA at 30.7%, against 31.3% for "
    "2018–20 (difference −0.7 points, 95% CI −9.2 to +7.9). The data rule out a decline larger than 7.8 points. Timing, game-count "
    "thresholds and the draft itself tell the same story, and top-150 recruits left college as early as before. Comparing "
    "classes without a common window produces a false 9-point decline. The early-entry pool shrank. The elite pipeline into the NBA did not."))

# 1 -----------------------------------------------------------------
B.append(H1("Introduction"))
B.append(P(
    "In April 2026 the NBA announced 71 early-entry candidates for its draft, the fewest since 2003 [1]. The 2016–19 average was 203. "
    "The collapse followed the NCAA's interim NIL policy, which let college athletes earn money from endorsements starting July 1, 2021 [2]. "
    "Coaches and executives now describe NIL money as a reason players stay in school [3], and McDaniel, Meehan and Stephenson [4] find "
    "that after the 2021 NIL and transfer rule changes, fewer top-100 draft prospects entered the draft, with the largest effects among "
    "players projected outside the first round."))
B.append(P(
    "Those findings are about who declares. A front office cares about something else: whether the players who become NBA players still "
    "arrive, and when. A shrinking pool could mean talent is being held back from the league. It could also mean that marginal prospects "
    "who would not have stuck now have a better option than declaring. The two readings point in different directions for draft "
    "strategy, for two-way and G League roster planning, and for how college programs pitch NIL to recruits."))
B.append(P(
    "We test the second question on a population fixed before any NIL decision was made: the top 150 recruits in each of four high school "
    "classes. The outcome is playing in an NBA regular-season game, measured the same way for every class. The draft is a front-office "
    "forecast of NBA value [5]. Playing in a game is the realized result, and it counts the undrafted players who reach the league while "
    "dropping drafted players who never do. The paper makes three points. First, the 2021 class, the first to spend every college season "
    "under NIL, reached the NBA at the same rate and pace as the three classes before it. Second, comparing classes without a common "
    "follow-up window manufactures a decline that is not there. Third, the shrinking early-entry pool and the unchanged pipeline are "
    "compatible: the top of the recruit distribution leaves as early as it did before, and the pool shrank elsewhere."))
B.append(P(
    "The scope is deliberately narrow. There is one class fully exposed to NIL, and NIL arrived alongside other rule changes. We describe "
    "what happened to the first NIL-era class. We do not estimate the causal effect of NIL alone."))

# 2 -----------------------------------------------------------------
B.append(H1("Policy Background"))
B.append(P(
    "Four changes overlap with the 2021 class (Table 1). The one-time transfer exception made every first-time transfer immediately "
    "eligible from the 2021–22 academic year [6], so NIL and free transfer reached the 2021 class on the same day. The NCAA's COVID "
    "eligibility waiver gave an extra season to every Division I winter athlete who competed in 2020–21 [7]. That waiver went to the 2018, "
    "2019 and 2020 classes and not to 2021, which enrolled a year later. On the league side, the 2023 collective bargaining agreement added "
    "a third two-way contract slot per team [8], opening more marginal NBA jobs for every class's later seasons. Alternative routes to the "
    "pros also changed, but skipping college was not a post-NIL phenomenon in this sample: 2, 3, 7 and 5 recruits in the 2018 to 2021 "
    "classes went pro without playing college basketball."))
B.append(TABLE(
    [["Change", "Date", "2018 class", "2019 class", "2020 class", "2021 class"],
     ["NIL permitted", "Jul 2021", "Year 4 only", "Years 3–4", "Years 2–4", "All years"],
     ["One-time transfer exception", "2021–22", "Year 4", "Years 3–4", "Years 2–4", "All years"],
     ["COVID extra season", "Oct 2020", "Yes", "Yes", "Yes", "No"],
     ["Third two-way slot", "2023–24", "Seasons 6+", "Seasons 5+", "Seasons 4+", "Seasons 3+"],
     ["Skipped college (count)", "", "2", "3", "7", "5"]],
    [2560, 1000, 1450, 1450, 1450, 1450],
    "**Table 1.** Policy changes and the classes they reached. Years are college years after high school; seasons are NBA seasons after high school.",
    note="The 2021 class is the only one with NIL and free transfer from its first college season, and the only one without the COVID extra season."))
B.append(P(
    "Two consequences follow. First, any difference between 2021 and earlier classes belongs to the bundle, not to NIL alone. Second, the "
    "comparison classes were partly exposed to NIL in their later college years, which pulls any difference toward zero. The 2018 class is "
    "the cleanest comparison: 94% of its drafted players had no NIL-era college season. We report it separately in Section 5.4."))

# 3 -----------------------------------------------------------------
B.append(H1("Data"))
B.append(H2("Recruits"))
B.append(P(
    "We take the 247Sports Composite top 150 for the high school classes of 2018, 2019, 2020 and 2021 [9], 600 recruits in all. Each has "
    "a continuous composite rating between 0.92 and 1.00, which serves as the pre-treatment talent measure. The rating was fixed before "
    "any recruit in the sample made a college or NIL decision."))
B.append(H2("NBA outcomes"))
B.append(P(
    "We define season *k* as the NBA season ending in the spring of the class year plus *k*.[[fn:For the 2021 class, season 2 is 2022–23, a one-and-done player's rookie season, and season 5 is 2025–26, the last complete season.]] "
    "First NBA regular-season appearance comes from the Basketball-Reference player index, saved August 3, 2026 and covering seasons through "
    "2025–26 [10]. Games and minutes per season come from Basketball-Reference league totals for 2018–19 through 2025–26, using the "
    "regular-season table only [10]. Draft outcomes come from complete pick lists for the 2018 to 2026 drafts. Every recruit who reached the "
    "NBA was matched to exactly one Basketball-Reference player, and the count of NBA games agrees with the appearance flag for all 600 "
    "recruits.[[fn:Terrence Clarke (2020, #8) died in April 2021, before the draft. He stays in the denominator. Removing him raises the 2020 rate by 0.2 points.]]"))
B.append(H2("College careers"))
B.append(P(
    "College seasons come from Barttorvik's Division I player-season files for 2018–19 through 2025–26 [11], which carry a player identifier "
    "that persists across seasons and schools. We matched 577 of the 600 recruits. The other 23 never played Division I basketball: 17 took "
    "a professional route (G League Ignite, Overtime Elite, the NBL Next Stars program or prep school to the draft), and the rest went to a "
    "junior or Canadian college or did not enroll. The source records seasons played, not seasons enrolled, so a redshirt year looks the same "
    "as a year away from Division I, and junior college seasons are missing."))
B.append(H2("Matching audit"))
B.append(P(
    "Names were matched with a curated alias list and checked in three ways: against a hand-verified, sourced coding of all 230 undrafted "
    "recruits in the 2018 and 2021 classes, by a fuzzy-name scan for near misses, and by comparing each recruit's college from Barttorvik "
    "with the college Basketball-Reference lists for the matched NBA player. The last check found three errors, two same-name collisions "
    "and one nickname. All were corrected before the analysis reported here (Appendix A)."))

# 4 -----------------------------------------------------------------
B.append(H1("Methods"))
B.append(H2("A common window"))
B.append(P(
    "The classes have been observed for different lengths of time: eight NBA seasons for 2018 and five for 2021. Counting whether a recruit "
    "has *ever* played gives older classes more chances to succeed. The primary outcome is therefore whether a recruit played an NBA game by "
    "season 5. This matches a four-year draft window, since a player drafted four years after high school debuts in season 5. Every class is "
    "fully observed through season 5, so there is no censoring inside the window."))
B.append(H2("Primary contrast"))
B.append(P(
    "We compare the 2021 class with the pooled 2018–20 classes as a difference in proportions with a Wald interval. A rating-adjusted version "
    "fits a logistic regression of the outcome on a 2021 indicator and the composite rating, then averages predicted probabilities with the "
    "indicator set to 1 and to 0. Its interval comes from 2,000 bootstrap resamples drawn within class. We lead with the confidence interval, "
    "reading its 90% lower bound as a one-sided 95% bound on how large a decline the data can rule out. For readers who want a formal "
    "equivalence test [12], we also report one at ±10 points, about a third of the 31% base rate. The margin was set after the abstract-stage "
    "analysis, so we treat that test as descriptive and draw no conclusion that rests on it alone."))
B.append(H2("Timing"))
B.append(P(
    "To test whether the 2021 class arrived at a different pace, we fit a discrete-time hazard model [13] to person-seasons 2 through 5, "
    "where recruit *i* is at risk in season *s* until his first NBA game:", after=60))
B.append(EQ(
    mr("logit ", True) + msub(mr("h"), mr("is")) + mr(" = ") + msub(mr("α"), mr("s")) + mr(" + ") + mr("β") + msub(mr("R"), mr("i"))
    + mr(" + ") + mr("δ") + msub(mr("N"), mr("i")) + mr(" + ") + msub(mr("θ"), mr("s")) + msub(mr("N"), mr("i")), 1))
B.append(P(
    "Here *α*ₛ are season effects, *R*ᵢ is the composite rating and *N*ᵢ marks the 2021 class. We report exp(*δ*) from the model without "
    "the interaction terms *θ*ₛ and a likelihood-ratio test of the interaction. Season 1 is excluded because only 5 of 600 recruits debuted "
    "that early."))
B.append(H2("Class-level reference"))
B.append(P(
    "With one fully exposed class, sampling error within classes is not the only uncertainty. Classes differ for reasons unrelated to policy. "
    "We therefore compare every class, not just 2021, with the other three, and set 2021's difference against that spread."))
B.append(H2("Pipeline measures"))
B.append(P(
    "To test whether elite recruits stayed in college longer, we use the share of each class playing Division I basketball in years 2, 3 "
    "and 4 after high school. Year 5 is excluded because only the 2018–20 classes had the COVID extra season. Year 1 is excluded because "
    "a redshirt season cannot be told apart from not enrolling in the source data. We also report the number drafted within a year of high "
    "school and the median age at the draft."))

# 5 -----------------------------------------------------------------
B.append(H1("Results"))
B.append(H2("The same share arrive"))
B.append(TABLE(
    [["Class", "Seasons observed", "Drafted within 4 years", "Played by season 5", "Ever played"],
     ["2018", "8", "36 (24.0%)", "50 (33.3%)", "60 (40.0%)"],
     ["2019", "7", "38 (25.3%)", "46 (30.7%)", "56 (37.3%)"],
     ["2020", "6", "37 (24.7%)", "45 (30.0%)", "53 (35.3%)"],
     ["2021", "5", "34 (22.7%)", "46 (30.7%)", "46 (30.7%)"],
     ["2018–20 pooled", "", "111 (24.7%)", "141 (31.3%)", "169 (37.6%)"]],
    [1700, 1500, 2050, 2050, 1700],
    "**Table 2.** NBA outcomes by high school class, top 150 recruits per class.",
    note="Played by season 5 is the primary outcome. Ever played is shown only to illustrate the follow-up problem in Section 5.2."))
B.append(P(
    "Forty-six of 150 recruits in the 2021 class played an NBA game by season 5 (30.7%), against 141 of 450 in the 2018–20 classes (31.3%). "
    "The difference is −0.7 points (95% CI −9.2 to +7.9). The data rule out a decline larger than 7.8 points, a quarter of the base rate. "
    "Adjusting for the composite rating moves the estimate to +0.4 points (−7.4 to +8.0). The equivalence test at ±10 points gives p = 0.016."))
B.append(P(
    "Against the class-to-class spread, 2021 is unremarkable. Class rates run from 30.0% to 33.3%, with a standard deviation of 1.5 points "
    "against 3.8 points expected from binomial noise alone. Each class compared with the other three differs by +2.9 (2018), −0.7 (2019), "
    "−1.6 (2020) and −0.7 points (2021). The 2021 class sits in the middle of that range."))
B.append(P(
    "The pace of arrival matches as well (Figure 1). By season 2, the one-and-done rookie year, 16.0% of the 2021 class had played against "
    "14.7% of earlier classes. By season 3 the shares were identical at 21.3%. In the hazard model the 2021 odds ratio is 1.05 (0.72 to 1.52), "
    "and the season-by-class interaction is not significant (p = 0.45). The 2021 curve dips below the band in season 4 (24.7% against "
    "26.9%, difference −2.2, −10.2 to +5.8) and closes the gap in season 5, when 9 of its 46 arrivals debuted, against 6, 9 and 5 in the "
    "earlier classes. Part of that catch-up comes from the COVID year: four-year college players in the 2018–20 classes could stay a fifth "
    "season and debut in season 6, outside the window, while their 2021 counterparts debuted in season 5. That asymmetry favors 2021 at "
    "season 5 and does not apply at season 4, which is why we report both."))
B.append(FIGURE("fig_arrival.png", 1950, 1020,
    "**Figure 1.** Cumulative share of each class that has played an NBA game, by NBA season after high school. The band is the range of the "
    "2018–20 classes."))
B.append(P(
    "The composite rating still sorts recruits as well as it did. Its area under the curve for reaching the NBA is 0.83, 0.83, 0.75 and 0.77 "
    "across the four classes, and each 0.01 of rating multiplies the odds of arriving by 1.79."))

B.append(H2("Unequal follow-up manufactures a decline"))
B.append(FIGURE("fig_window.png", 1950, 960,
    "**Figure 2.** Share of each class that played an NBA game inside the five-season window (blue) and after it (orange). Older classes have "
    "had more seasons to produce late arrivals."))
B.append(P(
    "Without a common window, the 2021 class looks worse. Of the 2018 class, 40.0% have now played in the NBA, against 30.7% of 2021, a "
    "difference of −9.3 points (90% CI −18.4 to −0.3) that a one-sided test would call a significant decline. All of it is follow-up time. "
    "The 2018, 2019 and 2020 classes produced 10, 10 and 8 arrivals in season 6 or later, seasons the 2021 class has not yet played "
    "(Figure 2). Inside the window, the 2018 to 2021 gap is −2.7 points (−13.2 to +7.9)."))
B.append(P(
    "The same bias applies to any comparison of recent and older cohorts on an outcome that accumulates with time: career length, second "
    "contracts, rotation minutes or bust rates. Recent classes will look worse until they have had the same number of seasons."))

B.append(H2("The pool shrank, the pipeline did not"))
B.append(FIGURE("fig_pool_pipeline.png", 2160, 990,
    "**Figure 3.** (A) NBA early-entry candidates by draft year, from the league's initial announcement each year. The shaded years include "
    "seniors holding a COVID extra season. (B) Share of each top-150 class playing Division I basketball in years 2 to 4 after high school."))
B.append(P(
    "Early-entry candidates fell 48% below the 2016–19 average by 2025 and 65% by 2026 (Figure 3A). The top-150 classes show no matching "
    "change (Figure 3B). The share of the 2021 class still playing Division I basketball was 77.3% in year 2, identical to the earlier "
    "classes, and 70.7% in year 3 against 69.6%. Year 4 is the one place retention may have risen: 67.3% against 60.9% (difference +6.4, "
    "−2.3 to +15.2, p = 0.17)."))
B.append(P(
    "The top of the distribution did not wait longer. The number drafted within a year of high school was 16, 19, 22 and 22 across the four "
    "classes, and the median age at the draft fell from 20.5 to 19.7. Whatever kept players in school did not keep these players. The "
    "year-4 uptick, if real, comes from recruits who by their fourth year were not leaving early anyway. This fits McDaniel et al. [4], who "
    "find the decline in draft entry concentrated among prospects projected outside the first round. The early-entry pool shrank at its "
    "fringe, among players who were unlikely to reach the NBA either way."))

B.append(H2("Robustness"))
B.append(TABLE(
    [["Specification", "2021", "Comparison", "Difference (95% CI)"],
     ["Primary: played by season 5", "30.7%", "31.3%", "−0.7 (−9.2 to +7.9)"],
     ["Comparison class 2018 only", "30.7%", "33.3%", "−2.7 (−13.2 to +7.9)"],
     ["Played by season 4", "24.7%", "26.9%", "−2.2 (−10.2 to +5.8)"],
     ["College route only (n = 583)", "29.0%", "29.7%", "−0.7 (−9.2 to +7.8)"],
     ["10 or more NBA games in window", "27.3%", "28.0%", "−0.7 (−8.9 to +7.6)"],
     ["41 or more NBA games in window", "20.0%", "21.8%", "−1.8 (−9.2 to +5.7)"],
     ["Drafted within 4 years", "22.7%", "24.7%", "−2.0 (−9.8 to +5.8)"],
     ["Drafted within 5 years", "25.3%", "26.0%", "−0.7 (−8.7 to +7.4)"]],
    [3700, 1100, 1300, 2700],
    "**Table 3.** The 2021 class against the 2018–20 classes under alternative definitions. Differences are in percentage points.",
    note="College route only drops the 17 recruits who never played college basketball. Game counts use regular-season games through season 5; the 2019–20 and 2020–21 seasons were shortened, which slightly lowers counts for the 2018–20 classes."))
B.append(P(
    "No specification changes the picture (Table 3). The estimates run from −0.7 to −2.7 points and every interval includes zero. Raising "
    "the bar from one game to 10 or 41 games answers the concern that added two-way slots might fill the count with one-game appearances: "
    "the 2021 class matches its predecessors at every threshold. Removing recruits who skipped college leaves the result unchanged, so "
    "alternative pro routes are not hiding a shift among college players. The 2018-only comparison, the least contaminated by NIL, has the "
    "widest interval because it uses one class instead of three."))

# 6 -----------------------------------------------------------------
B.append(H1("Limitations"))
B.append(P(
    "**One exposed class.** At the class level the effective sample is four, with one exposed. The within-class interval understates "
    "uncertainty about class-level shocks, which is why we set 2021 against the spread of the other classes."))
B.append(P(
    "**Bundled changes.** NIL and free transfer reached the 2021 class together, and the class also missed the COVID extra season. The "
    "design cannot separate them, and offsetting effects would produce the same flat total."))
B.append(P(
    "**Early NIL.** The 2021 class's first college season, 2021–22, came before the NIL market matured. McDaniel et al. [4] report effects "
    "that grow over time. Later classes may differ. The 2022 class completes its window after the 2026–27 season."))
B.append(P(
    "**Partly exposed comparisons.** The 2019 and 2020 classes spent part of their college careers under NIL. That pulls the comparison "
    "toward zero, which is why the 2018-only contrast matters despite its width."))
B.append(P(
    "**Precision.** The data rule out declines larger than about 8 points. Smaller changes, which could matter to a single team's draft "
    "board, are not ruled out."))
B.append(P(
    "**Measurement.** College seasons are seasons played, so redshirt years and junior college seasons are invisible. The composite rating "
    "is the only talent control. Pre-college performance data, such as 16U summer circuit statistics, would sharpen it."))

# 7 -----------------------------------------------------------------
B.append(H1("Implications"))
B.append(P(
    "For front offices, the shrinking early-entry list is a poor signal of incoming talent at the top. Top-150 recruits who become NBA "
    "players still arrive at the same rate and the same pace, and the best of them still leave after a year. What changed is the fringe "
    "of the pool: marginal prospects who would once have declared and gone unselected now have a reason to stay. That matters for "
    "second-round and undrafted free-agent scouting, which this paper does not test directly."))
B.append(P(
    "For college programs, the first NIL-era class gives no sign that NIL-era careers raise or lower a top recruit's chance of reaching the "
    "league. So far, NIL competes for players on where they play and how long they stay, not on whether they make it."))
B.append(P(
    "For analysts, cohort comparisons need equal follow-up. Without it, a nine-point decline appears where none exists. Matched windows "
    "should be the default whenever recent classes are compared with older ones."))
B.append(P(
    "There is an old saying that money doesn't change people, it shows you who they are. The first NIL-era class is consistent with it. "
    "Money arrived on the first day of their college careers, and the recruits bound for the NBA got there at the same rate, at the same "
    "pace and as early as the classes before them. We cannot observe motivation, only where players ended up, and on that measure NIL "
    "money did not hold the best prospects back or wear down their chances. It changed the choice for players at the margin. Whether "
    "that holds as NIL budgets grow is a question for the 2022 and later classes."))

B.append(HU("Data and Code Availability"))
B.append(P(
    "All data used in this paper, the scripts that build them from public sources, and the script that prints every number reported "
    "here are available at https://github.com/JRTrippett/ssac27-nil-draft. The analysis uses only public data on recruiting "
    "rankings, college and NBA statistics and draft results; no private or personal data are involved."))

# references -----------------------------------------------------------
B.append(HU("References"))
REFS = [
    "NBA. (2026, April 27). 2026 NBA Draft early entry candidates. https://pr.nba.com/2026-nba-draft-early-entry-candidates. Earlier years from the NBA's annual announcements, 2015–2025.",
    "NCAA. (2021, June 30). NCAA adopts interim name, image and likeness policy. NCAA.org.",
    "American Press. (2025, June 25). Money's influence: How NIL is reshaping NBA draft. americanpress.com.",
    "McDaniel, C., Meehan, B., & Stephenson, E. F. (2025). Should I stay or should I go? The effect of NIL and transfer rule changes on college basketball players entering the NBA draft. *Journal of Sports Economics, 26*(5), 543–561. https://doi.org/10.1177/15270025251328254",
    "Berri, D. J., Brook, S. L., & Fenn, A. J. (2011). From college to the pros: Predicting the NBA amateur player draft. *Journal of Productivity Analysis, 35*(1), 25–35.",
    "NCAA Division I Board of Directors. (2021, April 28). Ratification of the one-time transfer exception for all sports, effective 2021–22.",
    "NCAA. (2020, October 14). DI Council extends eligibility for winter sport student-athletes. https://www.ncaa.org/news/2020/10/14/di-council-extends-eligibility-for-winter-sport-student-athletes",
    "NBA. (2023, April). NBA and NBPA reach tentative deal on new collective bargaining agreement. NBA.com.",
    "247Sports. Composite player rankings, classes of 2018, 2019, 2020 and 2021.",
    "Sports Reference LLC. Basketball-Reference.com: NBA & ABA player index (accessed August 3, 2026) and league totals, 2018–19 to 2025–26 (accessed November 17, 2026).",
    "Torvik, B. T-Rank (barttorvik.com). Division I player season statistics, 2018–19 to 2025–26 (accessed November 2026).",
    "Lakens, D. (2017). Equivalence tests: A practical primer for t tests, correlations, and meta-analyses. *Social Psychological and Personality Science, 8*(4), 355–362.",
    "Singer, J. D., & Willett, J. B. (1993). It's about time: Using discrete-time survival analysis to study duration and the timing of events. *Journal of Educational Statistics, 18*(2), 155–195.",
]
for i, r in enumerate(REFS, 1):
    B.append(P(f"[{i}] {r}", after=100, sz=20))

# appendix ------------------------------------------------------------
B.append(HU("Appendix", before=240))
B.append(P("**A. Data corrections.** The cross-check of college records against Basketball-Reference found three errors, all corrected before analysis. "
           "Jaylin Williams (2019, #119, Auburn) had inherited the draft selection and NBA record of a different Jaylin Williams (Arkansas), "
           "who is himself the 2020 #88 recruit. Malachi Smith (2021, #146, Dayton) had been matched to a different Malachi Smith. "
           "Jeenathan Williams (2018, #124, Buffalo) is listed by Basketball-Reference as Nate Williams and played five games in 2022–23, "
           "season 5 for his class. A fourth correction, A.J. Green (2018, #81, Northern Iowa), was made earlier from the player index. "
           "Net of all four, the 2018 class gained two arrivals and the 2019 and 2021 classes each lost one."))
B.append(P("**B. Exploratory: recruit tier.** Among the top 50 of each class, 56.0% of the 2021 class played by season 5 against 60.7% of "
           "2018–20 (−4.7, −20.5 to +11.2). Among ranks 51 to 150, the shares were 18.0% and 16.7% (+1.3, −7.3 to +10.0). The top-50 "
           "comparison has 50 recruits in the exposed class, too few to read a difference of this size."))

BODY = "".join(B)

# ---------------------------------------------------------------- assemble
doc = open(os.path.join(U, "word", "document.xml"), encoding="utf-8").read()
a = doc.index("<w:body>") + len("<w:body>")
b = doc.index("<w:sectPr")
doc = doc[:a] + BODY + doc[b:]
if 'xmlns:r=' not in doc[:3000]:
    raise SystemExit("missing r namespace")
open(os.path.join(U, "word", "document.xml"), "w", encoding="utf-8").write(doc)

fn = open(os.path.join(U, "word", "footnotes.xml"), encoding="utf-8").read()
fa = fn.index('<w:footnote w:id="1"')
fb = fn.index("</w:footnotes>")
notes = []
for i, t in enumerate(FOOTNOTES, 1):
    notes.append(f'<w:footnote w:id="{i}"><w:p><w:pPr><w:pStyle w:val="FootnoteText"/></w:pPr>'
                 f'<w:r><w:rPr><w:rStyle w:val="FootnoteReference"/>{CAM}<w:sz w:val="20"/></w:rPr><w:footnoteRef/></w:r>'
                 f'<w:r><w:rPr>{CAM}<w:sz w:val="20"/><w:szCs w:val="20"/></w:rPr><w:t xml:space="preserve"> {esc(t)}</w:t></w:r></w:p></w:footnote>')
fn = fn[:fa] + "".join(notes) + fn[fb:]
open(os.path.join(U, "word", "footnotes.xml"), "w", encoding="utf-8").write(fn)

rels_p = os.path.join(U, "word", "_rels", "document.xml.rels")
rels = open(rels_p, encoding="utf-8").read()
rels = re.sub(r'<Relationship Id="rId8"[^>]*/>', "", rels)        # template's YouTube hyperlink, no longer used
srcmap = {"fig_arrival.png": "fig2_first_game.png", "fig_window.png": "fig4_window.png", "fig_pool_pipeline.png": "fig_pool_pipeline.png"}
add = ""
for i, f in enumerate(IMGS, 1):
    shutil.copy(os.path.join(FIG, srcmap[f]), os.path.join(U, "word", "media", f))
    add += (f'<Relationship Id="rIdFig{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" '
            f'Target="media/{f}"/>')
rels = rels.replace("</Relationships>", add + "</Relationships>")
open(rels_p, "w", encoding="utf-8").write(rels)

if os.path.exists(OUT):
    os.remove(OUT)
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(U):
        for f in files:
            full = os.path.join(root, f)
            z.write(full, os.path.relpath(full, U))
print("footnotes:", len(FOOTNOTES), "figures:", len(IMGS), "wrote", OUT)
