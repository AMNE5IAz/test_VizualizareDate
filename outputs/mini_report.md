# DataTel – mini-raport churn & retentie

## Context & obiectiv
- Set de 300 clienti (venit lunar, satisfactie, vechime, tichete, plati intarziate, churn).
- Obiectiv: intelegere churn, scor simplu de risc, selectie oferta de retentie sub buget 3 000 EUR.

## Analiza descriptiva (corespunde cerintei: 1–2 grafice)
- Venit lunar: medie 81.3 EUR, mediana 67.3, min 8.6, max 303.2 (std 55.9).
- Vechime (luni): medie 32.3, mediana 34; satisfactie medie 7.1.
- Structura planuri: Standard 121, Basic 111, Premium 68.
- Churn global: **2.7%**; pe planuri: Basic 0.9%, Premium 1.5%, Standard 5.0.
- Pe regiuni: Centru 3.6%, Chisinau 2.4%, Nord 2.7%, Sud 1.8; Segmente: Individual 2.2%, SME 3.9.
- Grafice folosite: `outputs/monthly_revenue_hist.png` (distributie venit), `outputs/churn_by_plan.png` (churn pe plan).

## Analiza diagnostica (cerinta: 2 grafice churn vs satisfactie, churn vs nr tichete)
- Satisfactie medie: churn=1 -> 5.98 vs churn=0 -> 7.14.
- Activitate suport/plati: tichete 2.88 vs 2.00; plati intarziate 1.38 vs 1.04 (churn vs non).
- Churn pe benzi satisfactie: 1–4 -> 100%, 5–7 -> 4.2%, 8–10 -> 0.6 (grafic `outputs/churn_by_satisfaction_band.png`).
- Churn pe benzi de tichete (0-1, 2-3, 4+): vezi `outputs/churn_by_tickets_band.png`.
- Corelatii cu churn: satisfactie -0.179 (driver principal), tichete +0.103, vechime ~0.
- Insight: churn creste puternic cand satisfactia <7; tichete multe si plati intarziate adauga risc.

## Analiza predictiva (scor simplu)
- Reguli scor: +2 (satisfactie<6), +2 (tichete>3), +1 (plati>=2), +1 (vechime<12), +1 (autopay=0).
- Categorii: Low (0–2), Medium (3–4), High (5+). Rata churn: Low 1.7%, Medium 2.4%, High 18.8.
- Fisier complet cu scoruri: `outputs/clients_with_risk.csv`.

## Analiza prescriptiva (buget 3 000 EUR, doar High)
- Ipoteza: oferta creste probabilitatea de retentie cu +30pp (cap la 95%).
- Selectie sub buget dupa NetValueOffer: **14 clienti**, cost total ~449 EUR, marja asteptata dupa oferta ~2 713 EUR.
- Top 5 recomandati: C175, C148, C286, C099, C250 (detalii in `outputs/retention_recommendations.csv`).
- Rationale: NetValueOffer pozitiv si cost mic; toti sunt High risk cu potential mare de marja salvata.

## Concluzii & recomandari (pt. slide final)
- Satisfactia este principalul driver al churn-ului; prioritar imbunatatirea experientei pentru scor <7.
- Retentie targetata pe High risk (scor ≥5) cu oferta dedicata; cost mic vs marja recuperata.
- Reduceti timpul de rezolvare pentru clienti cu multe tichete; monitorizati platile intarziate.
- Cresteti adoptia Autopay la clienti noi/riscuri mari.
- Urmariti churn pe planuri: Standard are rata cea mai mare (5%).
