"""Local review-only lead workflow. No network calls or message sending."""
import argparse, csv, html, json, re
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

STOP = {'replied','opted_out','bounced','paused','closed'}
EMAIL = re.compile(r'^[^\s@]+@[^\s@]+\.[^\s@]+$')
SERVICES = set(json.loads((Path(__file__).parent/'data/services.json').read_text())['services'])

def weekday_after(d, count):
    while count:
        d += timedelta(days=1)
        if d.weekday() < 5:
            count -= 1
    return d

def gate(r):
    if r.get('status') in STOP: return 'suppressed'
    if r.get('verification') != 'pass': return 'verification required'
    if not all(r.get(k) for k in ('business','country','source_url','checked_on','evidence','verification_note')): return 'evidence missing'
    if not (str(r['source_url']).startswith('https://') and r.get('website','').startswith(('https://','http://'))): return 'source or official site missing'
    if r.get('service') not in SERVICES: return 'service unconfirmed'
    if not EMAIL.fullmatch(r.get('contact_email','')): return 'business email missing or invalid format'
    if r.get('permission_confirmed') is not True or r.get('permission_basis') not in ('explicit_consent','inbound_request') or not r.get('permission_evidence'): return 'human-confirmed permission required'
    return 'review ready'

def next_followup(r, today):
    if gate(r) != 'review ready' or not r.get('initial_sent_on'): return ''
    sent = r.get('followup_sent_dates',[])
    if not isinstance(sent,list) or len(sent)>=2: return ''
    try:
        initial = date.fromisoformat(r['initial_sent_on'])
        last = date.fromisoformat(sent[-1]) if sent else initial
        if initial>today or last>today or last<initial: return ''
    except (ValueError, TypeError): return ''
    due = weekday_after(last, 2 if sent else 1)
    return due.isoformat() + (' (due for review)' if today>=due else ' (upcoming)')

def run(rows, out, today):
    out.mkdir(parents=True,exist_ok=True)
    records=[]; seen=set()
    for r in rows:
        key=(r.get('business','').strip().casefold(),r.get('country','').strip().casefold())
        email=r.get('contact_email','').strip().casefold()
        keys=[('business',key)] + ([('email',email)] if email else [])
        state='duplicate — review' if any(k in seen for k in keys) else gate(r)
        seen.update(keys)
        subject=body=''
        if state=='review ready' and not r.get('initial_sent_on'):
            subject=r.get('subject','').strip(); body=r.get('draft','').strip()
            if not subject or not body: state='draft missing'
            elif not any(x in body.lower() for x in ('opt out','unsubscribe','no further','no follow-up')): state='opt-out language missing'; subject=body=''
        follow=next_followup(r,today) if state=='review ready' else ''
        records.append({'business':r.get('business',''),'country':r.get('country',''),'niche':r.get('niche',''),'demand_type':r.get('demand_type','unknown'),'evidence':r.get('evidence',''),'source_url':r.get('source_url',''),'service':r.get('service',''),'state':state,'subject':subject if state=='review ready' else '', 'draft':body if state=='review ready' else '', 'followup_review':follow,'status':r.get('status','')})
    counts=Counter(r['state'] for r in records)
    with (out/'review_queue.csv').open('w',newline='',encoding='utf-8-sig') as f:
        fields=['business','country','niche','demand_type','evidence','source_url','service','state','subject','draft','followup_review','status']; w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(records)
    esc=lambda s:html.escape(str(s))
    cards=''.join(f'<div class="metric"><small>{esc(k)}</small><strong>{v}</strong></div>' for k,v in sorted(counts.items()))
    table=''.join('<tr>'+''.join(f'<td>{esc(r[k])}</td>' for k in ('business','country','demand_type','service','state','evidence','source_url','followup_review'))+'</tr>' for r in records)
    drafts=''.join(f'<article><h3>{esc(r["business"])}</h3><b>{esc(r["subject"])}</b><pre>{esc(r["draft"])}</pre></article>' for r in records if r['draft']) or '<p>No drafts ready for review.</p>'
    report=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>AI by Faraz | Research Office</title><style>body{{margin:0;background:#101318;color:#e8e9ed;font:15px system-ui}}main{{max-width:1200px;margin:auto;padding:28px}}h1{{color:#e4c17e}}small,p{{color:#bac0cc}}.grid{{display:flex;flex-wrap:wrap;gap:12px}}.metric,article{{background:#1c2129;border:1px solid #343c48;border-radius:12px;padding:18px;margin:8px 0}}strong{{display:block;font-size:30px;margin-top:8px}}.scroll{{overflow:auto}}table{{border-collapse:collapse;width:100%;background:#1c2129}}th,td{{padding:12px;border-bottom:1px solid #343c48;text-align:left;vertical-align:top;min-width:100px;overflow-wrap:anywhere}}pre{{white-space:pre-wrap;font:inherit}}.agents{{display:flex;gap:8px;flex-wrap:wrap}}.agents span{{border:1px solid #8c744c;border-radius:8px;padding:10px}}</style><main><small>AI BY FARAZ / LOCAL REVIEW OFFICE</small><h1>Research & opportunity dashboard</h1><p>Report date: {today} · {len(records)} input records · No messages sent by this software.</p><div class="agents"><span>01 Demand research</span><span>02 Verification</span><span>03 Drafts</span><span>04 Follow-ups</span><span>05 Reporting</span></div><h2>Review summary</h2><div class="grid">{cards}</div><h2>Research queue</h2><div class="scroll"><table><tr><th>Business</th><th>Country</th><th>Demand</th><th>Service</th><th>Review state</th><th>Evidence</th><th>Source</th><th>Follow-up</th></tr>{table}</table></div><h2>Drafts for human review</h2>{drafts}<p>Weekday dates exclude weekends only. Review local holidays, time zones, consent, sender identity and opt-out requirements before any communication. Verification is evidence-based, not a guarantee.</p></main></html>'''
    (out/'dashboard.html').write_text(report,encoding='utf-8')
    print(f'{len(records)} input records; {dict(counts)}. Outputs: {out}/dashboard.html and review_queue.csv. Nothing sent.')

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--input',default='data/leads.json'); p.add_argument('--out',default='output'); p.add_argument('--today',default=date.today().isoformat()); a=p.parse_args(); rows=json.loads(Path(a.input).read_text(encoding='utf-8')); assert isinstance(rows,list),'Input must be a JSON array'; run(rows,Path(a.out),date.fromisoformat(a.today))
if __name__=='__main__': main()
