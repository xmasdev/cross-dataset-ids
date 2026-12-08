"""Assemble reports/13_BTP_final_report.md: new opening chapters (reports/_front.md) + the method, results and
conclusions of reports/09_final_report.md, with citations reduced to the 12 kept references and all sections, tables
and figure references renumbered.    python tools/build_project_report.py && python tools/build_docs.py reports/13_BTP_final_report.md"""
import os, re
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "reports")
front = open(os.path.join(R, "_front.md")).read()
old = open(os.path.join(R, "09_final_report.md")).read()
cut = lambda a, b: old[old.index(a): old.index(b)]
meth = cut("## 8. Proposed Methodology", "## 9. Implementation")
impl = cut("## 9. Implementation", "## 10. Results and Discussion")
res = cut("## 10. Results and Discussion", "## 11. Limitations")
audit = res[res.index("### 10.3"): res.index("### 10.4")]
res = res.replace(audit, "")
lim = cut("## 11. Limitations", "## 12. Conclusion")
concl = cut("## 12. Conclusion", "## 13. References")
app = old[old.index("## Appendix A."):]
# ------------------------------------------------------------------ headings
meth = meth.replace("## 8. Proposed Methodology", "## 9. Phase II: Proposed Methodology (BRACE)")
meth = re.sub(r"^### 8\.(\d)", r"### 9.\1", meth, flags=re.M)
impl = impl.replace("## 9. Implementation", "## 10. Implementation")
res = res.replace("## 10. Results and Discussion", "## 11. Results and Discussion")
audit = audit.replace("### 10.3 The mid-semester feature selection, re-examined", "### 8.3 Exact re-evaluation of the mid-semester feature selection")
lim = lim.replace("## 11. Limitations", "## 12. Limitations")
concl = concl.replace("## 12. Conclusion and Future Work", "## 13. Conclusion and Future Work")
body = audit + meth + impl + res
SEC = {"10.1": "11.1", "10.2": "11.2", "10.3": "8.3", "10.4": "11.3", "10.5": "11.4", "10.6": "11.5", "10.7": "11.6", "10.8": "11.7",
       "10.9": "11.8", "10.10": "11.9", "10.11": "11.10", "10.12": "11.11", "10.13": "11.12"}
fix_sec = lambda t: re.sub(r"(?<![\d.])10\.(\d{1,2})(?![\d])", lambda m: SEC.get(m.group(0), m.group(0)), t)
body, lim, concl, app = map(fix_sec, (body, lim, concl, app))
body = body.replace("(Section 7)", "(Section 8)").replace("Section 7 ", "Section 8 ")
# ------------------------------------------------------------------ citations: keep 12
CIT = {1: 1, 5: 2, 29: 2, 6: 3, 7: 4, 13: 5, 27: 6, 11: 7, 37: 8, 20: 9, 17: 9, 19: 10, 34: 11, 42: 12}
INLINE = {38: "(Heidari et al., 2019)", 39: "(Faramarzi et al., 2020)", 40: "(Li et al., 2020)", 41: "(Su et al., 2023)"}
def cite(t):
    t = re.sub(r"\s*\[(25|32|36)\]", "", t)
    def one(m):
        n = int(m.group(1))
        return INLINE[n] if n in INLINE else f"[{CIT[n]}]" if n in CIT else m.group(0)
    return re.sub(r"\[(\d+)\]", one, t)
body, lim, concl = map(cite, (body, lim, concl))
body = body.replace("(Figure 3)", "(figure above)").replace("(Figure 7)", "(figure above)")
# ------------------------------------------------------------------ new subsection: every approach side by side
allapp = """### 11.13 Every approach side by side

![Every approach tried in this project, on one axis: mean ROC AUC on a network the method was not trained on.](figures/r_approaches.png){width=92%}

The figure collects the whole project. Transferring a trained model, with or without alignment,
domain adaptation or the mid-semester feature selection, stays between 0.47 and 0.60. Two grey bars
look better, but each needs information a deployed detector does not have: the mid-semester
selection chose features on the test pairs, and the "best transfer" bar picks the best model for
each target with hindsight. Everything that calibrates on the target's own traffic, without a
single attack label, is above 0.91, and BRACE is within 0.011 of a model given the target's labels.

"""
body = body + allapp
refs = """## 14. References

[1] M. Cantone, C. Marrocco, and A. Bria, "Machine learning in network intrusion detection: a
cross-dataset generalization study," *IEEE Access*, vol. 12, pp. 144489–144508, 2024.

[2] I. Sharafaldin, A. H. Lashkari, and A. A. Ghorbani, "Toward generating a new intrusion
detection dataset and intrusion traffic characterization," in *Proc. ICISSP*, 2018.

[3] N. Moustafa and J. Slay, "UNSW-NB15: a comprehensive data set for network intrusion detection
systems," in *Proc. Military Communications and Information Systems Conference (MilCIS)*, 2015.

[4] N. Moustafa, "A new distributed architecture for evaluating AI-based security systems at the
edge: Network TON_IoT datasets," *Sustainable Cities and Society*, vol. 72, 2021.

[5] S. Layeghy, M. Baktashmotlagh, and M. Portmann, "DI-NIDS: Domain invariant network intrusion
detection system," *Knowledge-Based Systems*, 2023.

[6] Y. Ganin et al., "Domain-adversarial training of neural networks," *Journal of Machine Learning
Research*, vol. 17, no. 59, pp. 1–35, 2016.

[7] A. Mojtahedi, F. Sorouri, A. N. Souha, A. Molazadeh, and S. S. Mehr, "Feature selection-based
intrusion detection system using genetic whale optimization algorithm and sample-based
classification," arXiv:2201.00584, 2022.

[8] N. Chopra and M. M. Ansari, "Golden jackal optimization: A novel nature-inspired optimizer for
engineering applications," *Expert Systems with Applications*, vol. 198, 116924, 2022.

[9] A. Marandon, L. Lei, D. Mary, and E. Roquain, "Adaptive novelty detection with false discovery
rate guarantee," *Annals of Statistics*, vol. 52, no. 1, pp. 157–183, 2024.

[10] S. Bates, E. Candès, L. Lei, Y. Romano, and M. Sesia, "Testing for outliers with conformal
p-values," *Annals of Statistics*, vol. 51, no. 1, pp. 149–178, 2023.

[11] D. Arp et al., "Dos and don'ts of machine learning in computer security," in *Proc. USENIX
Security Symposium*, 2022.

[12] Y. Liu and J. Xie, "Cauchy combination test: a powerful test with analytic p-value calculation
under arbitrary dependency structures," *Journal of the American Statistical Association*,
vol. 115, no. 529, pp. 393–402, 2020.

```{=typst}
#pagebreak()
```

"""
doc = front + body + lim + concl + refs + app
doc = doc.replace("![NSUT logo](figures/nsut_logo_placeholder.png){width=2.6cm}", '```{=typst}\n#image("figures/nsut_logo_placeholder.png", width: 2.6cm)\n```')
# ------------------------------------------------------------------ tables renumbered in order of appearance
labels = re.findall(r"\*\*Table (\w+)\.", doc); TM = {l: str(i + 1) for i, l in enumerate(labels)}
assert len(set(labels)) == len(labels), labels
doc = re.sub(r"\bTables? (\w+)\b", lambda m: m.group(0).replace(m.group(1), TM.get(m.group(1), m.group(1))), doc)
leftover = sorted(set(re.findall(r"\[(\d+)\]", body + lim + concl)) - {str(i) for i in range(1, 13)})
open(os.path.join(R, "13_BTP_final_report.md"), "w").write(doc)
print("tables:", len(labels), "| citations outside 1-12:", leftover)
