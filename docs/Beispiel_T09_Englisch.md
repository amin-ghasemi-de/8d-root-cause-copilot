# Beispiel-Lauf T09 – Englische Kundenreklamation

> Originalausgabe des Langdock-Agenten, 28.11.2026. Fiktive Daten. Alle Kennzahlen wurden gegen die SPC-API nachgeprüft.

## Eingabe

```
Customer complaint: weld seam on bracket K-300 looks too thin on several parts, batch L26206, delivered last week. Please send 8D within 10 days.
```

## Antwort

**⚠️ CRITICAL – Immediate containment within 24 h**

Your message repeats the complaint from earlier, so I'm now giving the full analysis in English. The SR-2 comparison query has run, and it changes the picture. The customer deadline is **8 Dec 2026**. I've assumed the defect is in the current production period; the batch-level evidence is below.

## Classification

- **Failure mode:** a-dimension too small / lack of fusion. FMEA F-01, F-02, F-03 (MAG welding SR-1/SR-2), **B = 9** ("reduced bracket strength, fracture in the field possible"). Source: FMEA_K300.csv.
- **Urgency: critical.** B = 9 and a customer complaint. A repeat failure exists (8D-2026-002). Source: Leitfaden_8D_und_Ishikawa.md.
- **Assumptions:** the machine that produced L26206 is not yet confirmed. The SPC data for L26206 points to SR-2 (see below).

## SPC findings

- **SR-2 (a-dimension, 02–20 Nov 2026): not stable.** 32 control-rule violations (R1–R3), the first on 2 Nov (shift F). The mean fell from about 2.98 to 2.80 mm, against a nominal of 3.15 mm. Cpk is 0.93 ("not capable") and Ppk is 0.52, so the process is not stable.
- **Six values below the 2.7 mm lower limit:** L26205 (2×, 19 Nov, shift F), **L26206 (2.66 mm, 19 Nov, shift S)**, L26207 (3×, 20 Nov, shift F). The violations involve both shifts, so this looks like a systematic drift (wear or parameters), not a single incident.
- **SR-1 (same period, data up to 20 Nov): stable.** No rule violations, Cpk 2.27, Ppk 2.26, no values out of tolerance. SR-1 has no data for 21–28 Nov, so it cannot be fully excluded for that window.

Source: SPC queries for SR-1 and SR-2, A_MASS, 31 Oct–28 Nov 2026.

## Similar 8D reports / lessons learned

| 8D | Machine | Relevance |
|---|---|---|
| 8D-2026-002 | SR-1 | **High.** Same failure mode (a-dimension, lack of fusion), caused by a worn contact tip. Fix: fixed contact-tip change every 8 h. The transfer to SR-2 is still open in D7. |
| 8D-2026-004 | SR-2 | Medium. Voltage set to 26 V instead of 22–24 V after a program change. Check that this setting was reverted. |
| 8D-2025-014 | SR-1 | Low. Porosity from a leaking gas hose. Not the same failure mode. |

**Lessons-learned gap:** the contact-tip interval was implemented only on SR-1. AA-SW-01 Rev. E still specifies "change as needed" for SR-2. This is the systemic gap that 8D-2026-002 pointed to.

## Root-cause hypotheses (6M)

| 6M | Hypothesis | Evidence (source) | Status |
|---|---|---|---|
| Machine | Worn contact tip on SR-2, unstable arc, insufficient penetration | AA-SW-01 §3; 8D-2026-002 D4; SR-2 drift | **To verify (most likely)**. Drift is confirmed by data; the tip has not been inspected. |
| Machine | Wire feed fluctuating / torch position shifted | F-02, F-03 | To verify |
| Machine | Gas flow too low | F-04; 8D-2025-014 | To verify |
| Machine | Parameters changed on SR-2 (e.g., voltage, as in 8D-2026-004) | 8D-2026-004 | To verify |
| Material | Wire batch G3Si1 or shielding gas for L26206 | AA-SW-01 §1; 8D-2026-002 (other batch checked) | To verify; L26206 not checked |
| Method | Contact-tip interval only implemented on SR-1 | 8D-2026-002 D7; AA-SW-01 §3 | **Plausible systemic cause** (not yet proven) |
| Method | Out-of-tolerance SPC values not acted on (reaction plan: stop machine, quarantine parts) | AA-SW-01 §5; SPC data | To verify |
| Measurement | 5 parts per shift miss lack of fusion at the start of the seam | AA-SW-01 §4; F-01 | Escape cause (see below) |
| Man | Shift-start checks not documented | AA-SW-01 §2 | To verify |
| Environment | No indications | – | Unlikely |

**Confirmed by data so far:** SR-2 process instability and drift (SPC). The root cause for L26206 is **not yet confirmed**.

**Escape cause (why not detected):** the a-dimension is sampled (5 parts/shift) and the SPC review is monthly (AA-SW-01 §4–5; F-18, RPZ 224). In 8D-2026-002, the monthly review missed a downward trend over 10 days. Here, out-of-tolerance values were recorded on 19–20 Nov, but the parts were apparently not blocked. This needs to be checked.

## 8D draft D1–D4

**D1 – Team (proposal)**
Quality (team lead), maintenance, MAG welding production, production planning, shift supervisor, customer service.

**D2 – Problem description**
- **What:** a-dimension (fillet weld) of K-300 brackets too small; the customer reports it looks too thin on several parts.
- **Where:** batch L26206; SR-2 most likely, SR-1 not yet excluded for 21–28 Nov.
- **When:** delivered KW 47/2026. Production 19 Nov, shift S (per SPC).
- **How much:** batch L26206, total quantity open. Out-of-tolerance values also in L26205 and L26207.

**D3 – Immediate actions (proposal, team decision)**
1. Quarantine batch L26206 in stock and shipping. Inform the customer and clarify returns.
2. 100 % a-dimension check (fillet gauge) on L26206 and on SR-2 lots since 2 Nov (L26179 onward). Consider the same for L26205 and L26207.
3. Change the contact tip on SR-2 now, record the wear, and check the gas flow on SR-2.
4. Review the SR-2 parameter record and program since 26 Oct (voltage, wire feed).
5. Evaluate the shift logs for SR-2 from 2 Nov.

**D4 – Most likely cause (provisional) and next checks**
Most likely, a worn contact tip on SR-2 with no fixed change interval causes insufficient penetration and too small a-dimension. The escape is caused by sampling and the monthly SPC review. To confirm:
1. Check the SR-2 contact tip (bore dimension, compare with 8D-2026-002).
2. Trace L26206 to machine, shift, wire batch and gas bottle.
3. Check the SR-2 program and voltage setting against AA-SW-01 (22–24 V).
4. Section or macro-etch a reclaim part; check lack of fusion at the seam start.
5. Measure the SR-2 gas flow.

## Proposal D5–D7 (proposal – for the team to assess)

- **D5:** fixed 8 h contact-tip change on SR-2 too, and align AA-SW-01 §3 for both machines. This closes the open point from 8D-2026-002 and the recommendation in F-01.
- **D5:** daily a-dimension SPC with automatic alert instead of monthly (F-18). An alarm on the first out-of-tolerance value should stop the machine.
- **D6:** effectiveness check: Cpk a-dimension SR-2 ≥ 1.33 over 4 weeks after the change.
- **D7:** update FMEA F-01, F-02, F-03. Check whether 5 parts per shift is enough to detect lack of fusion. Carry the lessons learned into the work instructions for both machines.

## Open questions for the team

1. Which welding robot made L26206 (SR-2 is most likely)? Which shift and date exactly?
2. Exact delivery date and customer complaint date.
3. Total quantity of L26206 and affected parts (customer, stock, production).
4. Measured a-dimension of the complaint parts. Lack of fusion at the seam start: yes/no? Photo or section available?
5. Wire batch and gas bottle used for L26206.
6. Why were out-of-tolerance values on SR-2 (19–20 Nov) not followed by a stop and quarantine?
7. SPC data for SR-1 from 21 Nov onward.

**Next step:** I recommend that the team starts the containment (quarantine and SR-2 contact-tip change) today. I can prepare the 8D report as a document once the open questions are answered.