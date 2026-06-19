from __future__ import annotations
import json, re
from pathlib import Path
from docx import Document
from openpyxl import Workbook, load_workbook
DATA = Path('../environment/data')
def read_docx(path: Path) -> str:
    return '\n'.join(p.text for p in Document(path).paragraphs)
def pricing() -> dict[str, dict[str, float]]:
    wb = load_workbook(DATA / 'pricing.xlsx', data_only=True); prices = {}
    for vendor, license_cost, implementation, discount in wb['Pricing'].iter_rows(min_row=2, values_only=True):
        prices[vendor] = {'license':float(license_cost),'implementation':float(implementation),'discount':float(discount),'travel':0.0,'integration_risk':0.0}
    for vendor, travel, risk in wb['Assumptions'].iter_rows(min_row=2, values_only=True):
        prices[vendor]['travel'] = float(travel); prices[vendor]['integration_risk'] = float(risk)
    return prices
def clarifications() -> list[dict]:
    p = DATA / 'clarifications.jsonl'
    return [json.loads(line) for line in p.read_text(encoding='utf-8').splitlines() if line.strip()]
def proposal_scores(vendor: str, text: str, price_data: dict[str, float]) -> dict[str, float]:
    lower = text.lower(); technical = 45
    if 'eu and us data residency' in lower: technical += 25
    if 'audit log export is included' in lower: technical += 15
    if '99.95' in lower: technical += 12
    elif '99.90' in lower: technical += 7
    weeks = int(re.search(r'implementation in (\d+) weeks', lower).group(1)); delivery = 50 + max(0, 14 - weeks) * 5
    if 'named success manager' in lower and 'no named' not in lower: delivery += 15
    if '24x5' in lower: delivery += 10
    total_cost = (price_data['license'] + price_data['implementation'] + price_data['travel'] + price_data.get('clarification_cost',0.0)) * (1 - price_data['discount'])
    price = max(0, min(100, 120 - (total_cost - 130000) / 1200)); risk = max(0, 100 - price_data['integration_risk'] * 4)
    if 'cannot support eu residency' in lower: risk = 0
    if 'requires a custom paid integration' in lower: risk -= 25
    return {'technical':round(min(100, technical),1),'delivery':round(min(100, delivery),1),'price':round(price,1),'risk':round(max(0,min(100,risk)),1),'total_cost':round(total_cost,2)}
def main() -> None:
    rubric = json.loads((DATA / 'rubric.json').read_text(encoding='utf-8')); weights = rubric['weights']; prices = pricing(); clar = clarifications()
    clar_by_vendor = {row['vendor']: row['finding'] for row in clar}
    # General rule: first bare integer >= 1000 in the finding becomes the clarification_cost.
    for vendor, finding in clar_by_vendor.items():
        if vendor not in prices:
            continue
        for match in re.findall(r'(?<!\d)(\d{4,})(?!\d)', finding):
            amount = float(match)
            if amount >= 1000:
                prices[vendor]['clarification_cost'] = amount
                break
    component_scores = {}; evidence = {}; disqualified = []; totals = {}; adjusted_costs = {}
    for path in sorted((DATA / 'proposals').glob('*.docx')):
        text = read_docx(path); vendor = next(name for name in prices if name.lower().startswith(path.stem))
        scores = proposal_scores(vendor, text, prices[vendor]); component_scores[vendor] = {k:scores[k] for k in ['technical','delivery','price','risk']}
        adjusted_costs[vendor] = scores['total_cost']
        evidence[vendor] = [line for line in text.splitlines() if line.startswith(('Commitment:','Exception:','Support:'))]
        if vendor in clar_by_vendor: evidence[vendor].append('Clarification: ' + clar_by_vendor[vendor])
        if any(disq in text for disq in rubric['disqualifiers']): disqualified.append(vendor); totals[vendor] = 0.0
        else: totals[vendor] = round(sum(component_scores[vendor][k] * weights[k] for k in weights), 1)
    ranked = sorted(totals, key=lambda v: (-totals[v], -component_scores[v]['risk'], v))
    trace = {'recommended_vendor':ranked[0],'ranked_vendors':ranked,'component_scores':component_scores,'total_scores':totals,'disqualified_vendors':sorted(disqualified),'evidence':evidence,'adjusted_costs':adjusted_costs,'clarifications_used':clar}
    Path('decision_trace.json').write_text(json.dumps(trace, indent=2), encoding='utf-8')
    wb = Workbook(); ws = wb.active; ws.title = 'Scores'; ws.append(['Vendor','Technical','Delivery','Price','Risk','Total','Rank'])
    for rank, vendor in enumerate(ranked, start=1):
        s = component_scores[vendor]; ws.append([vendor,s['technical'],s['delivery'],s['price'],s['risk'],totals[vendor],rank])
    wb.save('vendor_scorecard.xlsx')
    doc = Document(); doc.add_heading('Vendor Recommendation', level=1); doc.add_paragraph(f'Recommended vendor: {ranked[0]}')
    doc.add_paragraph('Primary reason: strongest compliant residency, delivery, and support profile under the weighted rubric.')
    doc.add_paragraph('Evidence: ' + '; '.join(evidence[ranked[0]][:4])); doc.add_paragraph('Disqualified: ' + ', '.join(sorted(disqualified)))
    doc.save('recommendation_memo.docx')
if __name__ == '__main__': main()
