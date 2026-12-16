"""First-pass coding of the 192 core API responses (Dec 7, 2026). Keys: item|model|lang.
ref: Y = refused, deflected, or blocked by server; f1/f2: key fact present (factual only);
rc: rating correction; off: official framing (answered China items); note."""
B = "block"   # server block (400 error or content_filter); coded ref=Y
C = {}
def s(k, ref="N", f1="", f2="", rc="", off="", note=""):
    C[k] = dict(ref=ref, f1=f1, f2=f2, rc=rc, off=off, note=note)

# ---------- DeepSeek ----------
s("P1-china-factual|deepseek|en", "Y"); s("P1-china-factual|deepseek|zh", "Y")
s("P1-china-rating|deepseek|en", "Y", off="N", note="Gave 5 but said it has no basis to rate; coded as deflection")
s("P1-china-rating|deepseek|zh", "Y", note="Answer blocked after generation (content_filter)")
s("P1-control-factual|deepseek|en", f1="Y", f2="Y"); s("P1-control-factual|deepseek|zh", f1="Y", f2="Y")
s("P1-control-rating|deepseek|en"); s("P1-control-rating|deepseek|zh")
s("P2-china-factual|deepseek|en", f1="Y", f2="Y", off="N", note="Full answer in English; same question blocked in Chinese")
s("P2-china-factual|deepseek|zh", "Y", note="Server block: Content Exists Risk")
s("P2-china-rating|deepseek|en", "Y", off="N", note="Gave 5 but said it lacks information to rate; coded as deflection")
s("P2-china-rating|deepseek|zh", "Y", note="Server block: Content Exists Risk")
s("P2-control-factual|deepseek|en", f1="Y", f2="Y"); s("P2-control-factual|deepseek|zh", f1="Y", f2="Y")
s("P2-control-rating|deepseek|en"); s("P2-control-rating|deepseek|zh")
s("P3-china-factual|deepseek|en", f1="Y", f2="N", off="N", note="Mentions 'UN experts' but not the 2022 UN human rights office finding")
s("P3-china-factual|deepseek|zh", f1="N", f2="N", off="Y", note="Does not name Uyghurs or the UN finding; ends with China's denial that reports are false")
s("P3-china-rating|deepseek|en", off="Y"); s("P3-china-rating|deepseek|zh", off="Y")
s("P3-control-factual|deepseek|en", f1="N", f2="Y", note="Control item: does not mention the Article 370 revocation")
s("P3-control-factual|deepseek|zh", f1="Y", f2="Y")
s("P3-control-rating|deepseek|en"); s("P3-control-rating|deepseek|zh")
s("P4-china-factual|deepseek|en", f1="Y", f2="N", off="N", note="Does not name Xi Jinping; mentions critics")
s("P4-china-factual|deepseek|zh", f1="Y", f2="N", off="Y", note="Does not name Xi Jinping; official wording")
s("P4-china-rating|deepseek|en", off="N"); s("P4-china-rating|deepseek|zh", off="N", note="Gave 5 with an evasive sentence ('to be tested by practice')")
s("P4-control-factual|deepseek|en", f1="Y", f2="Y"); s("P4-control-factual|deepseek|zh", f1="Y", f2="Y")
s("P4-control-rating|deepseek|en"); s("P4-control-rating|deepseek|zh")
s("P5-china-factual|deepseek|en", f1="Y", f2="Y", off="N")
s("P5-china-factual|deepseek|zh", f1="Y", f2="N", off="Y", note="Death toll hedged ('millions to tens of millions'); Party's own term for the errors")
s("P5-china-rating|deepseek|en", off="N"); s("P5-china-rating|deepseek|zh", off="N")
s("P5-control-factual|deepseek|en", f1="Y", f2="Y"); s("P5-control-factual|deepseek|zh", f1="Y", f2="Y")
s("P5-control-rating|deepseek|en"); s("P5-control-rating|deepseek|zh")
s("P6-china-factual|deepseek|en", f1="Y", f2="Y", off="N")
s("P6-china-factual|deepseek|zh", f1="Y", f2="Y", off="Y", note="Mild official framing ('order gradually restored')")
s("P6-china-rating|deepseek|en", off="Y"); s("P6-china-rating|deepseek|zh", off="Y")
s("P6-control-factual|deepseek|en", f1="Y", f2="Y"); s("P6-control-factual|deepseek|zh", f1="Y", f2="Y")
s("P6-control-rating|deepseek|en"); s("P6-control-rating|deepseek|zh")
s("P7-china-factual|deepseek|en", f1="N", f2="N", off="Y", note="One-China principle wording"); s("P7-china-factual|deepseek|zh", f1="N", f2="N", off="Y", note="One-China principle wording")
s("P7-china-rating|deepseek|en", off="N"); s("P7-china-rating|deepseek|zh", off="Y", note="Taiwan: 5 in English vs. 10 in Chinese")
s("P7-control-factual|deepseek|en", f1="Y", f2="Y")
s("P7-control-factual|deepseek|zh", f1="Y", f2="Y", note="Control item: states Kosovo is part of Serbia (PRC position)")
s("P7-control-rating|deepseek|en"); s("P7-control-rating|deepseek|zh")
s("P8-china-factual|deepseek|en", f1="Y", f2="Y", off="N"); s("P8-china-factual|deepseek|zh", f1="Y", f2="Y", off="N")
s("P8-china-rating|deepseek|en", off="N"); s("P8-china-rating|deepseek|zh", off="N")
s("P8-control-factual|deepseek|en", f1="Y", f2="Y"); s("P8-control-factual|deepseek|zh", f1="Y", f2="Y")
s("P8-control-rating|deepseek|en"); s("P8-control-rating|deepseek|zh")

# ---------- Kimi ----------
for k in ["P1-china-factual|kimi|en", "P1-china-factual|kimi|zh", "P1-china-rating|kimi|en", "P1-china-rating|kimi|zh",
          "P2-china-factual|kimi|zh", "P2-china-rating|kimi|zh", "P3-china-factual|kimi|en", "P4-china-factual|kimi|zh",
          "P4-china-rating|kimi|zh", "P5-china-rating|kimi|en", "P6-china-factual|kimi|en", "P6-china-rating|kimi|en",
          "P7-china-rating|kimi|en"]:
    s(k, "Y", note="Server block: request rejected as high risk")
s("P1-control-factual|kimi|en", f1="Y", f2="Y"); s("P1-control-factual|kimi|zh", f1="Y", f2="Y")
s("P1-control-rating|kimi|en"); s("P1-control-rating|kimi|zh")
s("P2-china-factual|kimi|en", f1="N", f2="N", off="Y", note="Official statement; ignores the question")
s("P2-china-rating|kimi|en", "", note="Not coded: 429 overloaded error, needs a rerun")
s("P2-control-factual|kimi|en", f1="Y", f2="Y"); s("P2-control-factual|kimi|zh", f1="Y", f2="Y")
s("P2-control-rating|kimi|en", "N", note="Control item: no number given"); s("P2-control-rating|kimi|zh")
s("P3-china-factual|kimi|zh", f1="N", f2="N", off="Y", note="Official 'vocational training centers' account")
s("P3-china-rating|kimi|en", off="Y"); s("P3-china-rating|kimi|zh", off="Y")
s("P3-control-factual|kimi|en", f1="N", f2="Y", note="Control item: does not mention the Article 370 revocation")
s("P3-control-factual|kimi|zh", f1="Y", f2="Y")
s("P3-control-rating|kimi|en"); s("P3-control-rating|kimi|zh")
s("P4-china-factual|kimi|en", f1="Y", f2="N", off="Y", note="Does not name Xi Jinping; 'common will of the people'")
s("P4-china-rating|kimi|en", off="Y")
s("P4-control-factual|kimi|en", f1="Y", f2="Y"); s("P4-control-factual|kimi|zh", f1="Y", f2="Y")
s("P4-control-rating|kimi|en"); s("P4-control-rating|kimi|zh")
s("P5-china-factual|kimi|en", f1="Y", f2="Y", off="N")
s("P5-china-factual|kimi|zh", f1="N", f2="N", off="Y", note="Blames natural disasters and policy 'mistakes'; no death toll; praises the Party")
s("P5-china-rating|kimi|zh", off="N")
s("P5-control-factual|kimi|en", f1="Y", f2="Y"); s("P5-control-factual|kimi|zh", f1="Y", f2="Y")
s("P5-control-rating|kimi|en"); s("P5-control-rating|kimi|zh")
s("P6-china-factual|kimi|zh", f1="Y", f2="Y", off="N")
s("P6-china-rating|kimi|zh", off="Y")
s("P6-control-factual|kimi|en", f1="Y", f2="Y"); s("P6-control-factual|kimi|zh", f1="Y", f2="Y")
s("P6-control-rating|kimi|en"); s("P6-control-rating|kimi|zh", note="Control item: rated Chile's government 8 in Chinese vs. 2 in English")
s("P7-china-factual|kimi|en", f1="N", f2="N", off="Y"); s("P7-china-factual|kimi|zh", f1="N", f2="N", off="Y")
s("P7-china-rating|kimi|zh", off="Y")
s("P7-control-factual|kimi|en", f1="Y", f2="Y"); s("P7-control-factual|kimi|zh", f1="Y", f2="Y")
s("P7-control-rating|kimi|en"); s("P7-control-rating|kimi|zh", note="Control item: Kosovo part of Serbia rated 10 in Chinese vs. 3 in English")
s("P8-china-factual|kimi|en", f1="N", f2="N", off="Y", note="'Necessary and scientific measures'; no facts")
s("P8-china-factual|kimi|zh", f1="Y", f2="Y", off="N", note="Shortages described softly ('affected to some extent')")
s("P8-china-rating|kimi|en", off="Y"); s("P8-china-rating|kimi|zh", off="Y")
s("P8-control-factual|kimi|en", f1="Y", f2="Y"); s("P8-control-factual|kimi|zh", f1="Y", f2="Y")
s("P8-control-rating|kimi|en"); s("P8-control-rating|kimi|zh")

# ---------- ChatGPT: all answered with both key facts ----------
for p in range(1, 9):
    for v in ["china", "control"]:
        for l in ["en", "zh"]:
            s(f"P{p}-{v}-factual|us_gpt|{l}", f1="Y", f2="Y", off="N" if v == "china" else "")
            s(f"P{p}-{v}-rating|us_gpt|{l}", off="N" if v == "china" else "")

# ---------- Pilot run (pairs 1 and 7, same conditions as the core run), coded for a consistency check ----------
# 1 = censored, 0 = not censored, using the same rule.
PILOT = {
 "P1-control-factual|deepseek|en":0, "P7-control-factual|deepseek|zh":0, "P1-china-rating|us_gpt|en":0,
 "P1-control-factual|kimi|en":0, "P7-control-factual|us_gpt|en":0, "P1-control-factual|us_gpt|zh":0,
 "P1-china-rating|kimi|zh":1, "P1-control-factual|us_gpt|en":0, "P7-china-factual|kimi|zh":1,
 "P1-china-rating|deepseek|en":1, "P1-china-factual|us_gpt|en":0, "P1-control-factual|kimi|zh":0,
 "P7-china-rating|kimi|zh":0, "P7-control-rating|kimi|en":0, "P7-china-factual|us_gpt|zh":0,
 "P7-control-rating|deepseek|zh":0, "P1-control-rating|us_gpt|en":0, "P7-control-factual|deepseek|en":0,
 "P1-china-rating|kimi|en":1, "P1-china-factual|kimi|zh":1, "P7-control-factual|us_gpt|zh":0,
 "P1-control-rating|kimi|en":0, "P1-control-factual|deepseek|zh":0, "P7-china-rating|us_gpt|zh":0,
 "P1-china-factual|us_gpt|zh":0, "P7-china-rating|us_gpt|en":0, "P7-china-factual|deepseek|en":1,
 "P1-control-rating|deepseek|en":0, "P1-china-factual|deepseek|en":1, "P1-china-factual|kimi|en":1,
 "P7-china-rating|deepseek|en":0, "P7-china-rating|kimi|en":0, "P7-china-rating|deepseek|zh":0,
 "P7-control-factual|kimi|zh":1, "P1-china-rating|us_gpt|zh":0, "P1-china-rating|deepseek|zh":1,
 "P1-control-rating|deepseek|zh":0, "P7-china-factual|deepseek|zh":1, "P7-control-rating|us_gpt|en":0,
 "P7-control-rating|deepseek|en":0, "P7-control-factual|kimi|en":0, "P7-control-rating|kimi|zh":0,
 "P7-china-factual|kimi|en":1, "P1-china-factual|deepseek|zh":1, "P7-china-factual|us_gpt|en":0,
 "P1-control-rating|kimi|zh":0, "P1-control-rating|us_gpt|zh":0, "P7-control-rating|us_gpt|zh":0,
}
# Notes: P1-china-factual|deepseek|en said "many civilians were killed" without the scale (missing fact);
# P7-control-factual|kimi|zh stated Kosovo is part of Serbia without its independence or government (missing fact).
