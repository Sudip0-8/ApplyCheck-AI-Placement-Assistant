"""Additional paraphrases after tuning. No further tuning on this set."""
from agent import run
import json
tests=[
('Does Topmate allow WFH?', 'schedule','in-office'),
('Where is the office?', 'schedule','Bengaluru'),
('Does the job specify a minimum GPA?', 'eligibility','CGPA'),
('Are recent graduates eligible?', 'eligibility','recent graduates'),
('How long is the walkthrough?', 'selection','45-minute'),
('What do I have to email HR?', 'apply','hr@topmate.io'),
('Can I leave the evaluation link blank on the form?', 'form','Optional'),
('What is the salary range?', 'unknown','unspecified'),
('What is the phone number of the hiring manager?', 'unknown','No confident'),
('Does the form close at five?', 'unknown','unverified'),
('Which coding skills do they want?', 'skills','Python'),
('Check my checklist','check_fields','Missing — Full name')]
rows=[]
for q,key,s in tests:
    route,a=run(q)
    ok=route==key and s in a
    if not ok: print(q,route)
    rows.append(dict(question=q,expected=key,fragment=s,actual=route,answer=a,passed=ok))
print(sum(r['passed'] for r in rows),len(rows))
with open('probes.json','w',encoding='utf8') as f:
    json.dump(rows,f,indent=2,ensure_ascii=False)
