"""Optional local case analysis. One anonymous index case per person."""
import csv
from collections import defaultdict
from datetime import date

def analyze(records, cutoff):
    groups=defaultdict(list)
    seen=set()
    for r in records:
        if not r['person'] or r['person'] in seen:
            raise ValueError('Expected one index case per person')
        seen.add(r['person'])
        start=date.fromisoformat(r['release'])
        try:
            end=start.replace(year=start.year+3)
        except ValueError:
            end=start.replace(year=start.year+3,day=28)
        if end>cutoff or r['complete']!='1':
            continue
        event=date.fromisoformat(r['reconviction']) if r['reconviction'] else None
        if event and (event<=start or event>cutoff):
            raise ValueError('Invalid event date')
        key=(r['judge_code'],r['charge_band'],r['prior_band'],r['plea'],r['term_band'])
        groups[key].append(int(bool(event and event<=end)))
    return [(key,len(v),sum(v),round(sum(v)/len(v),4)) for key,v in groups.items() if len(v)>=30]

if __name__=='__main__':
    import sys
    with open(sys.argv[1],newline='') as f:
        for row in analyze(csv.DictReader(f),date.fromisoformat(sys.argv[2])):
            print(row)
