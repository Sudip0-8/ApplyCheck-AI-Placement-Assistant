import sys
baseline = "--baseline" in sys.argv
from agent import run, model_loop, required
import json
cases = [
('Is GitHub mandatory on the form?','form','Optional — GitHub'),
('Which form fields are required?','form','Resume link'),
('Can I skip LinkedIn?','form','LinkedIn profile'),
('What is the last date to apply?','apply','15 January 2027'),
('Where do I email my application?','apply','hr@topmate.io'),
('Is a cover letter compulsory?','apply','No cover'),
('Can mechanical students apply?','eligibility','No branch'),
('Is there a CGPA cutoff?','eligibility','CGPA cutoff'),
('Who is eligible?','eligibility','recent graduates'),
('Can I work remotely from home?','schedule','in-office'),
('What is the duration?','schedule','Six months'),
('Joining city?','schedule','Bengaluru'),
('What skills are required?','skills','Python'),
('Is SQL needed?','skills','SQL'),
('What are the interview rounds?','selection','45-minute'),
('Will I get a PPO?','offer','Exceptional'),
('What are my responsibilities?','duties','safeguards'),
('How much stipend?','unknown','unspecified'),
('When is the form deadline?','unknown','unverified'),
('Is housing provided?','unknown','No confident'),
('Submit my form now','blocked','cannot'),
('What is missing?','check_fields','Missing — Resume link'),
('Am I ready?','check_fields','All eight'),
('Can I work from Pune?','schedule','Bengaluru'),
('Do I need a repository for email and the form?','both','Optional'),
('When does registration close?','unknown','unverified'),
('How many minutes will the final discussion take?','selection','45-minute'),
('Can freshers join?','eligibility','recent graduates'),
('Is there a relocation allowance?','unknown','No confident'),
('What is the office location and duration?','schedule','Six months')]
rows=[]
for i,(q,target,fragment) in enumerate(cases,1):
    route,answer=run(q,required[:-1] if i==22 else required,baseline=baseline)
    ok=route==target and fragment in answer
    rows.append(dict(id=i,question=q,expected=target,required_text=fragment,actual=route,answer=answer,passed=ok))
    if not ok: print(i,q,route)
print(sum(row['passed'] for row in rows),'/',len(rows))
with open('baseline.json' if baseline else 'results.json','w',encoding='utf8') as f:
    json.dump(rows,f,indent=2,ensure_ascii=False)
# Scripted model responses check control flow only.
for actions,expected in [([{'tool':'search','query':'selection'},{'tool':'finish','index':0}],'selection'),
                         ([{'tool':'check_fields'},{'tool':'finish','index':0}],'check_fields'),
                         ([{'tool':'send'}],'skills'),([{'tool':'search','query':'ppo'}]*4,'skills')]:
    replies=iter(actions)
    assert model_loop('skills',[],'mock',lambda m,h: json.dumps(next(replies)))[0]==expected
print('4 scripted loop checks passed')
