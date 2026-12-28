"""Clean the 4 CSVs and write data.js for index.html (no server, no fetch).
Run: python build_data.py   (needs pandas)
"""
import pandas as pd
import numpy as np
import re
import json
from datetime import date, timedelta

DATA_DIR = __import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/../data'
OUT_FILE = __import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/data.js'

TOWN_ALIAS = {
    'madras': 'chennai', 'cbe': 'coimbatore', 'mdu': 'madurai',
    'tiruchirappalli': 'trichy', 'tiruppur': 'tirupur',
    'nellai': 'tirunelveli', 'tanjore': 'thanjavur'
}

def norm_town(t):
    return TOWN_ALIAS.get(str(t).strip().lower(), str(t).strip().lower())

def town_display(t):
    """Title-case cleaned town name for display: 'Mdu' -> 'Madurai', 'CHENNAI' -> 'Chennai'."""
    n = norm_town(t)
    return n.title()

def clean_phone(x):
    """Return 10-digit string or '' if missing/invalid."""
    if x is None or str(x).strip() == '':
        return ''
    d = re.sub(r'\D', '', str(x))
    if len(d) == 12 and d.startswith('91'):
        d = d[2:]
    if len(d) == 10:
        return d
    return ''  # show missing as missing, don't invent

def parse_date(s):
    """Parse multiple Indian date formats. Returns date or None."""
    if s is None or str(s).strip() == '':
        return None
    s = str(s).strip()
    for f in ('%Y-%m-%d', '%d/%m/%Y', '%d-%b-%y', '%d-%m-%Y', '%d/%m/%y'):
        try:
            return pd.to_datetime(s, format=f).date()
        except (ValueError, TypeError):
            pass
    return None

def shape(s):
    return re.sub(r'[A-Za-z]{3}', 'Mon', re.sub(r'\d', '9', str(s)))

def month_key(d):
    return f'{d.year:04d}-{d.month:02d}'

def main():
    L = lambda f: pd.read_csv(f, dtype=str, keep_default_na=False)
    bdms = L(f'{DATA_DIR}/bdms.csv')
    outlets = L(f'{DATA_DIR}/outlets.csv')
    visits = L(f'{DATA_DIR}/visit-log.csv')
    billing = L(f'{DATA_DIR}/billing-monthly.csv')

    # ---- Clean BDMS ----
    bdm_list = []
    for _, r in bdms.iterrows():
        bdm_list.append({
            'code': r['BDM Code'].strip(),
            'name': r['Name'].strip(),
            'territory': norm_town(r['Territory']),
            'phone': clean_phone(r['Phone']),
            'joined': str(r['Joined']).strip(),
        })

    # ---- Clean Outlets ----
    outlet_list = []
    outlet_by_code = {}
    for _, r in outlets.iterrows():
        code = r['Outlet Code'].strip()
        town = norm_town(r['Town'])
        lat = r['Latitude'].strip()
        lon = r['Longitude'].strip()
        lat_f = None
        lon_f = None
        try:
            lat_f = float(lat)
        except (ValueError, TypeError):
            pass
        try:
            lon_f = float(lon)
        except (ValueError, TypeError):
            pass
        onboarded = parse_date(r['Onboarded'])
        out = {
            'code': code,
            'name': r['Outlet Name'].strip(),
            'type': r['Type'].strip(),
            'town': r['Town'].strip(),
            'town_norm': town,
            'town_display': town_display(town),
            'owner': r['Owner Name'].strip(),
            'phone': clean_phone(r['Phone']),
            'onboarded': onboarded.isoformat() if onboarded else '',
            'credit_days': r['Credit Days'].strip(),
            'lat': lat_f,
            'lon': lon_f,
            'status': r['Status'].strip(),
            'latitude_raw': lat,
            'longitude_raw': lon,
        }
        outlet_list.append(out)
        outlet_by_code[code] = out

    # ---- Clean Billing ----
    billing['Units'] = pd.to_numeric(billing['Units'], errors='coerce')
    billing['Value'] = pd.to_numeric(billing['Value'], errors='coerce')
    billing['Month'] = billing['Month'].str.strip()

    billing_by_outlet = {}
    for _, r in billing.iterrows():
        code = r['Outlet Code'].strip()
        billing_by_outlet.setdefault(code, []).append({
            'month': r['Month'],
            'units': int(r['Units']) if pd.notna(r['Units']) else 0,
            'value': int(r['Value']) if pd.notna(r['Value']) else 0,
        })

    # ---- Compute billing status per outlet ----
    months_sorted = ['2026-02', '2026-03', '2026-04', '2026-05', '2026-06', '2026-07']
    jun = '2026-06'
    jul = '2026-07'
    MONTH_LABELS = {'2026-02': 'Feb 2026', '2026-03': 'Mar 2026', '2026-04': 'Apr 2026',
                    '2026-05': 'May 2026', '2026-06': 'Jun 2026', '2026-07': 'Jul 2026'}
    MONTH_SHORT = {'2026-02': 'Feb', '2026-03': 'Mar', '2026-04': 'Apr',
                   '2026-05': 'May', '2026-06': 'Jun', '2026-07': 'Jul'}

    def units_in(code, month):
        rows = billing_by_outlet.get(code, [])
        for r in rows:
            if r['month'] == month:
                return r['units']
        return 0

    def billed_in(code, month):
        return units_in(code, month) > 0

    # ---- Clean Visits ----
    def parse_visit_date(s):
        return parse_date(s)

    visits['_date'] = visits['Visit Date'].map(parse_visit_date)
    visit_by_outlet = {}
    for _, r in visits.iterrows():
        vd = r['_date']
        code = r['Outlet Code'].strip()
        visit_by_outlet.setdefault(code, []).append({
            'id': r['Visit ID'].strip(),
            'bdm_code': r['BDM Code'].strip(),
            'bdm_name': r['BDM Name'].strip(),
            'outlet_code': code,
            'outlet_name': r['Outlet Name'].strip(),
            'date': vd.isoformat() if vd else '',
            'date_raw': str(r['Visit Date']).strip(),
            'check_in': r['Check In'].strip(),
            'duration': r['Duration (mins)'].strip(),
            'purpose': r['Purpose'].strip(),
            'remarks': r['Remarks'].strip(),
        })

    # ---- Last visit date and last non-blank remark per outlet ----
    visit_summary = {}
    for code, rows in visit_by_outlet.items():
        dated = [v for v in rows if v['date']]
        if dated:
            last = max(dated, key=lambda v: v['date'])
            last_visit = last['date']
        else:
            last_visit = ''
        non_blank = [v for v in rows if v['remarks'].strip()]
        last_remark = non_blank[-1]['remarks'] if non_blank else ''
        visit_summary[code] = {'last_visit': last_visit, 'last_remark': last_remark}

    # Enrich outlets with visit summary
    for out in outlet_list:
        vs = visit_summary.get(out['code'], {'last_visit': '', 'last_remark': ''})
        out['last_visit'] = vs['last_visit']
        out['last_remark'] = vs['last_remark']

    # ---- Last 7 days window (counting back from 31 July 2026) ----
    cutoff_start = date(2026, 7, 25)
    cutoff_end = date(2026, 7, 31)

    def recently_visited(code):
        rows = visit_by_outlet.get(code, [])
        for v in rows:
            if v['date']:
                vd = date.fromisoformat(v['date'])
                if cutoff_start <= vd <= cutoff_end:
                    return True
        return False

    # ---- Build rankings per BDM ----
    rankings = {}
    for bdm in bdm_list:
        code = bdm['code']
        territory = bdm['territory']
        territory_outlets = [o for o in outlet_list if o['town_norm'] == territory]

        tier1 = []  # units fell June -> July (including stopped)
        tier2 = []  # no billing Jun/Jul but billed earlier

        for out in territory_outlets:
            oc = out['code']
            if recently_visited(oc):
                continue
            jun_units = units_in(oc, jun)
            jul_units = units_in(oc, jul)
            billed_jun = jun_units > 0
            billed_jul = jul_units > 0
            billed_earlier = any(billed_in(oc, m) for m in months_sorted if m not in (jun, jul))

            if billed_jun and jul_units < jun_units:
                decline = jun_units - jul_units
                jun_lbl = MONTH_LABELS[jun]
                jul_lbl = MONTH_LABELS[jul]
                reason = (f"Billing fell {jun_units}→{jul_units} units ({jun_lbl}→{jul_lbl})"
                          if jul_units > 0 else f"Stopped billing ({jun_units}→0 units, {jun_lbl}→{jul_lbl})")
                tier1.append({
                    'outlet': out,
                    'tier': 1,
                    'label': 'Billing down',
                    'decline': decline,
                    'reason': reason,
                    'jun_units': jun_units,
                    'jul_units': jul_units,
                })
            elif not billed_jun and not billed_jul and billed_earlier:
                # find last billing month
                last_bill = None
                for m in reversed(months_sorted):
                    if billed_in(oc, m):
                        last_bill = m
                        break
                # total units across all 6 months
                total_units = sum(units_in(oc, m) for m in months_sorted)
                reason = f"No billing {MONTH_LABELS[jun]}–{MONTH_LABELS[jul]}, last billed {MONTH_LABELS[last_bill] if last_bill else '—'}"
                tier2.append({
                    'outlet': out,
                    'tier': 2,
                    'label': 'Stopped billing',
                    'decline': 0,
                    'reason': reason,
                    'jun_units': jun_units,
                    'jul_units': jul_units,
                    'last_bill': last_bill,
                    'total_units': total_units,
                })

        tier1.sort(key=lambda x: -x['decline'])
        # most recent billed month first, then highest total units
        tier2.sort(key=lambda x: (-months_sorted.index(x['last_bill']) if x['last_bill'] else 99, -x['total_units']))

        combined = tier1 + tier2
        top8 = combined[:8]

        rankings[code] = {
            'bdm': bdm,
            'total_in_territory': len(territory_outlets),
            'skipped_recently_visited': len([o for o in territory_outlets if recently_visited(o['code'])]),
            'outlets': top8,
        }

    # ---- Assemble data.js ----
    data = {
        'generated_at': '2026-12-24',
        'bdms': bdm_list,
        'outlets': outlet_list,
        'billing_by_outlet': billing_by_outlet,
        'visits_by_outlet': visit_by_outlet,
        'rankings': rankings,
    }

    js = '// Auto-generated by build_data.py. Do not edit by hand.\nconst DATA = ' + json.dumps(data, default=str, indent=2) + ';\n'
    with open(OUT_FILE, 'w', encoding='utf-8') as f:
        f.write(js)

    print(f'Wrote {OUT_FILE}')
    print(f'BDMs: {len(bdm_list)}, Outlets: {len(outlet_list)}, Rankings computed for {len(rankings)} BDMs')

if __name__ == '__main__':
    main()
