#!/usr/bin/env python3
"""Clean a messy lead sheet: normalise phones/emails/dates, strip noise, remove duplicates.
Usage: python3 clean.py messy_leads.csv clean_leads.csv report.json
"""
import csv, json, re, sys, time, datetime

PHONE = re.compile(r'\D')
def norm_phone(v):
    d = PHONE.sub('', v or '')
    if d.startswith('0020'): d = d[4:]
    elif d.startswith('20') and len(d) > 11: d = d[2:]
    if len(d) == 11 and d.startswith('01'): return '+20' + d[1:]
    if len(d) == 10 and d.startswith('1'): return '+20' + d
    return None

def norm_email(v):
    v = (v or '').strip().lower().replace(' at ', '@').replace('(at)', '@')
    return v if re.fullmatch(r'[^@\s]+@[^@\s]+\.[a-z]{2,}', v) else None

def norm_name(v):
    return re.sub(r'\s+', ' ', (v or '').strip()).title()

def norm_date(v):
    v = (v or '').strip()
    for f in ('%Y-%m-%d', '%d/%m/%Y', '%d-%b-%Y'):
        try: return datetime.datetime.strptime(v, f).date().isoformat()
        except ValueError: pass
    return None

def norm_weight(v):
    try:
        w = float(str(v).strip())
        return round(w, 2) if w > 0 else None
    except (TypeError, ValueError):
        return None

def main(src, dst, rep):
    t0 = time.time()
    with open(src, newline='', encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    stats = {'rows_in': len(rows), 'fixed_phone': 0, 'bad_phone': 0, 'fixed_email': 0, 'bad_email': 0,
             'fixed_date': 0, 'bad_date': 0, 'missing_weight': 0, 'name_noise_stripped': 0,
             'duplicates_removed': 0, 'rows_out': 0}
    seen, out = {}, []
    for r in rows:
        name = norm_name(r['name'])
        if name != r['name']: stats['name_noise_stripped'] += 1
        raw_phone = r['phone']
        phone = norm_phone(raw_phone)
        if phone is None: stats['bad_phone'] += 1
        elif phone != raw_phone.replace(' ', ''): stats['fixed_phone'] += 1
        raw_email = r['email']
        email = norm_email(raw_email)
        if email is None: stats['bad_email'] += 1
        elif email != raw_email: stats['fixed_email'] += 1
        raw_date = r['requested_on']
        date = norm_date(raw_date)
        if date is None: stats['bad_date'] += 1
        elif date != raw_date: stats['fixed_date'] += 1
        w = norm_weight(r['weight_kg'])
        if w is None: stats['missing_weight'] += 1
        key = phone or email or (name + '|' + r['company']).lower()
        if key in seen:
            stats['duplicates_removed'] += 1
            continue
        seen[key] = True
        out.append({'name': name, 'phone': phone or '', 'email': email or '',
                    'company': r['company'].strip(), 'city': r['city'].strip(),
                    'service': r['service'], 'weight_kg': '' if w is None else w,
                    'requested_on': date or ''})
    with open(dst, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader(); w.writerows(out)
    stats['rows_out'] = len(out)
    stats['seconds'] = round(time.time() - t0, 3)
    json.dump(stats, open(rep, 'w'), indent=2)
    print(json.dumps(stats, indent=2))

if __name__ == '__main__':
    main(*sys.argv[1:4])
