"""python3 score_negative_claims.py ABSTRACTS.json   Count weak-evidence patterns in negative claims.

Input: {pmid: {"title": ..., "abstract": ...}}, as fetched from PubMed by the title rule in PROTOCOL.md.
The patterns were written before the matches were seen. A pattern is how the claim is argued, not proof that it is wrong.
"""
import json, re, sys, collections
NEGATIVE = r'\bdispensable|not required|no role|does not (bind|affect|require)'
PATTERNS = {
    'single condition': r'\b(in cell culture|in vitro|cultured cells|cell line|under (standard|normal|these) conditions|in (culture|yeast))\b',
    'no phenotype': r'\b(no (apparent|obvious|detectable|significant|gross)|without any apparent|viable and fertile|normal(ly)?|indistinguishable)\b',
    'redundancy untested': r'\b(paralog|redundan|family member|homolog)',
    'non-significance': r'\b(not (statistically )?significant|no significant difference|p\s*[>=]\s*0?\.0?5)\b',
    'overexpression or reporter only': r'\b(transient(ly)?|reporter (gene|assay|construct)|transfect|overexpress|episom)',
    'one time or stage': r'\b(embryonic|at E\d|adult|during development|at this stage)\b',
}
papers = json.load(open(sys.argv[1]))
hits = {}
for pmid, p in papers.items():
    text = (p['title'] + ' ' + p['abstract']).lower()
    if re.search(NEGATIVE, text):
        hits[pmid] = [name for name, rx in PATTERNS.items() if re.search(rx, text)]
print('negative claims', len(hits), 'with no pattern', sum(not v for v in hits.values()))
print('patterns per claim', dict(sorted(collections.Counter(len(v) for v in hits.values()).items())))
for name, n in collections.Counter(k for v in hits.values() for k in v).most_common():
    print(f'  {name}: {n}')
