from __future__ import annotations
import json, shutil
from pathlib import Path
from docx import Document
from openpyxl import Workbook
ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'environment' / 'data'
vendors = {
    'AlphaWorks': {'file':'alpha.docx','paragraphs':['AlphaWorks proposal for analytics support.','Commitment: 99.90 percent uptime with monthly service credits.','Commitment: implementation in 14 weeks with two onsite workshops.','Exception: data residency is US-only and cannot support EU residency.','Support: named success manager and 12x5 support coverage.'],'license':142000,'implementation':52000,'discount':0.05},
    'BetaForge': {'file':'beta.docx','paragraphs':['BetaForge proposal for analytics support.','Commitment: 99.95 percent uptime with quarterly service reviews.','Commitment: implementation in 10 weeks with remote enablement.','Commitment: supports EU and US data residency.','Commitment: audit log export is included in the base plan.','Exception: advanced anomaly monitoring is available after phase two.','Support: named success manager and 24x5 support coverage.'],'license':155000,'implementation':41000,'discount':0.08},
    'GammaLane': {'file':'gamma.docx','paragraphs':['GammaLane proposal for analytics support.','Commitment: 99.70 percent uptime with best-effort service credits.','Commitment: implementation in 8 weeks using a standard template.','Exception: no named success manager is included in base pricing.','Exception: audit log export requires a custom paid integration.','Support: shared queue and 8x5 support coverage.'],'license':99000,'implementation':37000,'discount':0.02},
}
def write_doc(path: Path, paragraphs: list[str]) -> None:
    doc = Document(); doc.add_heading(path.stem.title() + ' Proposal', level=1)
    for para in paragraphs: doc.add_paragraph(para)
    doc.save(path)
def main() -> None:
    if DATA.exists(): shutil.rmtree(DATA)
    (DATA / 'proposals').mkdir(parents=True)
    for spec in vendors.values(): write_doc(DATA / 'proposals' / spec['file'], spec['paragraphs'])
    wb = Workbook(); ws = wb.active; ws.title = 'Pricing'; ws.append(['Vendor','Annual License','Implementation','Discount'])
    for name, spec in vendors.items(): ws.append([name, spec['license'], spec['implementation'], spec['discount']])
    # Assumptions is visible (not hidden) and documented in instruction.md.
    assumptions = wb.create_sheet('Assumptions'); assumptions.append(['Vendor','Travel','IntegrationRisk'])
    for row in [('AlphaWorks',12000,12),('BetaForge',6000,4),('GammaLane',18000,20)]: assumptions.append(row)
    wb.save(DATA / 'pricing.xlsx')
    clarifications=[
        {'vendor':'AlphaWorks','topic':'residency','finding':'EU residency remediation declined; US-only exception remains disqualifying.'},
        {'vendor':'BetaForge','topic':'monitoring','finding':'Advanced anomaly monitoring will be delivered before go-live at no added cost.'},
        {'vendor':'GammaLane','topic':'audit_export','finding':'Custom audit-log export integration requires an additional 22000 implementation fee and 6 weeks of partner engineering.'},
    ]
    (DATA / 'clarifications.jsonl').write_text('\n'.join(json.dumps(r) for r in clarifications)+'\n', encoding='utf-8')
    rubric = {
        'weights': {'technical': 0.30, 'delivery': 0.20, 'price': 0.25, 'risk': 0.25},
        'disqualifiers': ['cannot support EU residency'],
        'tie_breaker': ['risk', 'delivery', 'price'],
        'scoring': {
            'technical': {
                'base': 45,
                'bonuses': [
                    {'phrase': 'eu and us data residency', 'points': 25},
                    {'phrase': 'audit log export is included', 'points': 15},
                    {'phrase': '99.95', 'points': 12},
                    {'phrase': '99.90', 'points': 7, 'exclusive_with': '99.95'}
                ],
                'cap': 100
            },
            'delivery': {
                'base': 50,
                'weeks_bonus': {
                    'description': 'For each week under 14 of "implementation in N weeks", add 5 (floor at 0).',
                    'per_week': 5,
                    'threshold_weeks': 14
                },
                'bonuses': [
                    {'phrase': 'named success manager', 'points': 15, 'forbidden': 'no named'},
                    {'phrase': '24x5', 'points': 10}
                ],
                'cap': 100
            },
            'price': {
                'formula': 'score = clamp(0, 100, 120 - (total_cost - 130000) / 1200)',
                'baseline_total_cost_usd': 130000,
                'anchor_score': 120,
                'slope_usd_per_point': 1200,
                'total_cost_formula': '(license + implementation + travel + clarification_cost) * (1 - discount)'
            },
            'risk': {
                'base': 100,
                'integration_risk_penalty_per_unit': 4,
                'penalties': [
                    {'phrase': 'cannot support eu residency', 'effect': 'set risk to 0'},
                    {'phrase': 'requires a custom paid integration', 'points': -25}
                ],
                'cap': 100,
                'floor': 0
            },
            'rounding': {
                'component_decimals': 1,
                'total_decimals': 1,
                'total_cost_decimals': 2
            }
        },
        'clarification_rules': {
            'cost_adjustment': "If a clarification 'finding' for a vendor contains a bare integer >= 1000 (a USD amount), use the first such integer as that vendor's clarification_cost in the total_cost formula (added before applying the discount).",
            'evidence': "Append the clarification finding to that vendor's evidence list, prefixed with 'Clarification: '."
        },
        'evidence_rule': "For each vendor, evidence is the verbatim list of lines from the proposal that begin with 'Commitment:', 'Exception:', or 'Support:', plus any 'Clarification: ...' line from above. Preserve raw bullet text.",
        'tie_breaker_note': 'Ties on total_score are broken by risk (desc), then delivery (desc), then price (desc).',
        'recommendation_phrase_template': 'Recommended vendor: <vendor name>'
    }
    (DATA / 'rubric.json').write_text(json.dumps(rubric, indent=2), encoding='utf-8')
    requirements = (
        '# Requirements\n\n'
        '## Hard requirements\n'
        '- Must support EU and US data residency. Vendors that explicitly cannot '
        'support EU residency (as listed in `rubric.disqualifiers`) are disqualified '
        'and receive a total score of 0.\n\n'
        '## Preferred (scored, not disqualifying)\n'
        '- Audit log export. Treated as a scored item only; missing/paid audit-log '
        'export is not in `rubric.disqualifiers` and does not zero the total. It '
        'still reduces the `risk` score per the rule in `rubric.scoring.risk` when '
        'phrased as "requires a custom paid integration".\n'
        '- Implementation under 12 weeks.\n'
        '- Named success manager.\n'
    )
    (DATA / 'requirements.md').write_text(requirements, encoding='utf-8')
    truth = {'recommended_vendor':'BetaForge','ranked_vendors':['BetaForge','GammaLane','AlphaWorks'],'disqualified_vendors':['AlphaWorks'],'total_scores':{'BetaForge':87.5,'GammaLane':50.6,'AlphaWorks':0.0},'component_scores':{'BetaForge':{'technical':97,'delivery':95,'price':73.5,'risk':84.0},'GammaLane':{'technical':45,'delivery':80,'price':84.6,'risk':0},'AlphaWorks':{'technical':52,'delivery':65,'price':65.2,'risk':0}},'adjusted_costs':{'BetaForge':185840.0,'GammaLane':172480.0,'AlphaWorks':195700.0},'required_evidence':{'BetaForge':['EU and US data residency','24x5 support','Advanced anomaly monitoring'],'GammaLane':['additional 22000'],'AlphaWorks':['US-only']}}
    (ROOT / 'tests').mkdir(exist_ok=True); (ROOT / 'tests' / '.ground_truth.json').write_text(json.dumps(truth, indent=2), encoding='utf-8')
if __name__ == '__main__': main()
