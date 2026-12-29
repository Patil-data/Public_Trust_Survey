"""Step 4: a short client summary."""
import json
from pptx import Presentation
from pptx.util import Inches, Pt

s = json.load(open("outputs/summary.json"))
now, then = s["party_2024"], s["party_2000"]
prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)

def slide(title, bullets, image=None):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    def box(x, y, w, h, lines, size, bold=False):
        tf = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)).text_frame
        tf.word_wrap = True
        for i, line in enumerate(lines):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.text, p.font.size, p.font.bold, p.space_after = line, Pt(size), bold, Pt(14)
    box(0.6, 0.4, 12, 1.2, [title], 28, True)
    if image:
        sl.shapes.add_picture(f"outputs/{image}", Inches(0.5), Inches(1.7), width=Inches(8.6))
        box(9.4, 2.0, 3.4, 4.8, bullets, 17)
    else:
        box(0.8, 2.0, 11.5, 5, bullets, 21)

slide(f"{s['distrust_last']:.0f}% of US adults now have hardly any confidence in the press",
      [f"Source: General Social Survey, {s['first_year']}-{s['last_year']}, {s['respondents']:,} respondents (all questions)",
       "Method: survey-weighted percentages, chi-square test, logistic regression"])
slide("Distrust has risen sharply over five decades",
      [f"{s['distrust_first']}% in {s['first_year']}", f"{s['distrust_last']}% in {s['last_year']}",
       "Survey collection changed in 2021 (more online), so compare across it with care"], "1_press_trend.png")
slide("The gap between parties has tripled since 2000",
      [f"2024: Republicans {now['Republican']:.0f}%, Democrats {now['Democrat']:.0f}%",
       f"2000: Republicans {then['Republican']:.0f}%, Democrats {then['Democrat']:.0f}%",
       f"Party and distrust are linked in 2024 (chi-square {s['chi2_2024']}, p < 0.001, Cramer's V {s['cramers_v']})"],
      "2_press_by_party.png")
slide("The press is not alone",
      ['Supreme Court and Congress lost the most ground since 2000', "Science and the military changed least"],
      "3_institutions_change.png")
slide("What this means, and what it does not",
      ["Test messages with each party group separately; an overall average hides the split",
       f"The model is modest (AUC {s['auc']}): background facts explain only part of a person's view",
       "These are links, not proof of cause",
       "The data is from the US, so it should not be applied to Indian voters"])
prs.save("outputs/client_summary.pptx")
