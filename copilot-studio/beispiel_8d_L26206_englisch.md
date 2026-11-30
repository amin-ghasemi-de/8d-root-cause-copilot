# Beispielausgabe Copilot Studio: Reklamation L26206 (Englisch)

Eingabe im Testbereich *Preview* (30.11.2026):

```
Customer complaint: weld seam on bracket K-300 looks too thin on several parts, batch L26206, delivered last week. Please send 8D within 10 days.
```

Tool-Aufrufe laut Debug-Modus: Los-Rückverfolgung ×6, SPC-Analyse ×1, Wissenssuche. Antwort unverändert, nur Quellenverweise entfernt. Alle Daten fiktiv.

---

## Preliminary 8D — K-300 weld thickness, batch L26206
**Status: investigation draft; actions below are proposed, not confirmed completed.**  
**Requested deadline: 2026-12-10**, assuming 10 calendar days from today, 2026-11-30. I can prepare the report here, but cannot send it externally.

### D1 — Team and priority
Proposed team: Quality lead, Welding Production, Maintenance, Production Planning and Logistics.

**Critical priority:** FMEA F-01 assigns severity **B = 9** because insufficient weld thickness can reduce strength and cause field fracture. The guide requires containment **within 24 h** and notification to plant management—by **2026-12-01** if receipt is today. Sources: *FMEA_K300.csv*; *Leitfaden_8D_und_Ishikawa.md*.

### D2 — Verified problem
**Tool: Los-Rückverfolgung**

| Batch | Production date / shift | Line / robot | Quantity | Weld-thickness sample, mm |
|---|---|---|---:|---|
| L26206 | 2026-11-19 / S | 2 / SR-2 | 250 | 2.66, 2.75, 2.75, 2.73, 2.78 — **nonconforming** |
| L36206, parallel batch | 2026-11-19 / S | 1 / SR-1 | 250 | 3.14, 3.13, 3.17, 3.12, 3.17 — conforming |

Specification: target **3,15 mm**, tolerance **2,7–3,6 mm**, per *AA-SW-01_MAG-Schweissen_K300.md*.

Both batches used wire **DC-G3Si1-2614**. **The wire batch is therefore excluded as the cause in this comparison.** This does not exclude SR-2-specific wire-feed problems.

The production sample confirms undersize, but does not establish how many of the **250 parts** are defective. Delivery timing remains customer-reported.

### D3 — Immediate containment
**Proposed actions:**
- Stop SR-2, notify the shift leader, and quarantine parts since the last conforming measurement, as required by *AA-SW-01_MAG-Schweissen_K300.md*.
- Arrange **100% weld-thickness inspection** of suspect stock at the customer, in transit and internally.
- Include adjacent nonconforming batches identified by **SPC-Analyse / Los-Rückverfolgung**:

| Batch | Quantity | Out-of-tolerance sample values, mm |
|---|---:|---|
| L26205 | 250 | 2.66, 2.63 |
| L26207 | 250 | 2.63, 2.66, 2.65 |

Their parallel batches **L36205** and **L36207** have conforming weld samples and the same wire batch **DC-G3Si1-2614**. Review the wider exposure back to the first process signal; do not limit containment to these three batches.

### D4 — Root-cause investigation
**Tool: SPC-Analyse.** No period was specified, so **2026-10-01 to 2026-11-20** was used.

SR-2 results: **74 subgroups / 370 measurements**, **Cpk 1.54**, **Ppk 0.72**, **33 rule violations**, first on **2026-10-29, shift F**, and **6 out-of-tolerance measurements**. Mean thickness fell from **3.151 mm** in the first half to **2.928 mm** in the second.

**Conclusion: unstable and not capable by Ppk; Cpk 1.54 alone is misleading.**

| Ishikawa category | Finding / verification needed |
|---|---|
| Machine | Leading hypothesis: worn contact tip. Inspect and retain the tip; also check wire-feed rollers and torch position. |
| Method | **Documented transfer failure:** the contact-tip replacement interval of **8 h** was introduced on SR-1 but not transferred to SR-2, which still specifies replacement “as needed.” |
| Material | Shared wire batch excluded by parallel-line comparison; check local feed and shielding-gas delivery separately. |
| Measurement | Investigate why recorded undersize and earlier SPC signals did not prevent shipment; verify gauge and inspection records. |
| People | Check maintenance and reaction-plan compliance; no operator cause is established. |
| Environment | Inspect local conditions; no current causal evidence established. |

The same contact-tip mechanism was confirmed previously on SR-1; transfer to SR-2 was explicitly **not implemented**. This supports the hypothesis, but does **not yet prove current SR-2 tip wear**. Sources: *8D-2026-002_Bindefehler_SR-1.md*; *AA-SW-01_MAG-Schweissen_K300.md*.

Relevant FMEA priorities: **F-01 contact-tip wear, RPZ 270; F-02 fluctuating wire feed, RPZ 162; F-03 torch displacement, RPZ 90; F-18 inspection escape during drift, RPZ 224**. Source: *FMEA_K300.csv*.

### D5–D7 — Correction, verification and prevention
**Proposed:**
- Preserve evidence, replace the contact tip, and verify weld thickness before restart.
- Apply and document the **8 h** contact-tip interval on SR-2; audit implementation on both robots.
- Verify actual settings against **180–200 A**, **22–24 V**, and shielding-gas flow **12–15 l/min**. Source: *AA-SW-01_MAG-Schweissen_K300.md*.
- Replace monthly-only SPC review with daily review and automatic warnings, as recommended by FMEA F-18.
- Demonstrate effectiveness through conforming measurements, stable control charts and reassessment of **both Cpk and Ppk**; update FMEA, work instructions and cross-machine lessons learned.

### D8 — Closure
Issue the evidence-backed 8D by **2026-12-10**, clearly marking any unfinished effectiveness checks as open—not completed.

**Please provide the customer’s affected quantity, photographs/returned samples and delivery reference to complete D2 and reconcile the shipment scope.**

*All underlying records are fictional demo data.*
