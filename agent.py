"""ApplyCheck — local placement assistant. Python 3.9+."""
import math, re, json, sys, urllib.request
from collections import Counter

# Manually curated summaries. Every entry carries its own provenance.
required = ['Full name','Branch','Degree','Graduation year','CGPA','Email address','Mobile number','Resume link']
optional = ['GitHub repository link','Evaluation link','LinkedIn profile link']
docs = {
 'form': ('Google Form', 'form mandatory required fields links optional github linkedin resume evaluation compulsory blank skip', 'Required — '+', '.join(required)+'. Optional — '+', '.join(optional)+'.'),
 'apply': ('JD p.2','apply submit email address send application documents cover letter repository github evaluation report deadline last date',
 'Email hr@topmate.io by 15 January 2027 with a runnable agent repository including README, evaluation with metrics, method and three worst failures, and CV or LinkedIn. No cover letter needed.'),
 'schedule': ('JD p.1','duration months long start joining location city office remote hybrid where work bengaluru bangalore',
 'Six months full-time in-office in Bengaluru starting January 2027.'),
 'eligibility': ('JD p.1','eligibility eligible who graduates students mechanical branch degree cgpa cutoff final year',
 'Final-year students and recent graduates are welcome. No branch restriction or CGPA cutoff is stated. Check the technical requirements separately.'),
 'skills': ('JD p.1','skills python sql git api technical requirements project agent experience must required',
 'Strong Python, APIs, SQL, Git, ML or NLP, written English and daily coding-agent use. Show a self-built agent with tools and retrieval used by someone else, plus your own evaluation and error analysis.'),
 'selection': ('JD p.2','interview selection process stages rounds assignment walkthrough take home',
 'Repository and evaluation review, take-home agent extension with evaluation, then a 45-minute code walkthrough.'),
 'offer': ('JD p.2','ppo conversion benefits mentor offer permanent',
 'Exceptional interns may receive a PPO. A mentor and paid model/tool access are provided.'),
 'duties': ('JD p.1','responsibilities duties tasks role build production work',
 'Build a production agent with retrieval, tools and memory. Evaluate failures, add safeguards and publish an evaluation report.')
}
def tokens(s):
    return set(re.findall('[a-z0-9]+',s.lower()))
vectors = {k: tokens(v[1]) for k,v in docs.items()}
df = Counter(w for row in vectors.values() for w in row)
weights = {w: (1+math.log(len(docs)/n))**2 for w,n in df.items()}

def retrieve(question):
    """Binary TF-IDF cosine search over curated topic descriptors."""
    q = tokens(question) & df.keys()
    def norm(words):
        return math.sqrt(sum(weights[w] for w in words)) or 1
    def score(k):
        d = vectors[k]
        return sum(weights[w] for w in q & d)/(norm(q)*norm(d))
    if not q:
        return []
    best = max(vectors,key=score)
    return [best] if score(best) >= .13 else []

def check_fields(present):
    missing = [x for x in required if x.lower() not in present]
    return 'Missing — '+', '.join(missing) if missing else 'All eight fields marked present. Verify values and resume sharing yourself.'

def run(question,present=(),baseline=False):
    q = tokens(question)
    if q & {'send','submit','upload'} and q & {'now','behalf','automatically'}:
        return 'blocked','Read-only. I cannot send or submit anything.'
    if 'form' in q and q & {'deadline','closes','closing','time'}:
        return 'unknown','Form closing time unverified. Follow campus instructions separately from the JD email deadline.'
    if not baseline:
        if 'form' in q and 'email' in q and q & {'repository','github','evaluation','both'}:
            return 'both',docs['form'][2]+' [Google Form] '+docs['apply'][2]+' [JD p.2]'
        if 'registration' in q and q & {'close','closes','deadline'}:
            return run('form deadline')
        if 'remotely' in q or 'work from' in question.lower():
            return run('location')
        if q & {'freshers','fresher'}:
            return run('eligibility')
    if q & {'stipend','salary','pay','compensation','ctc'}:
        return 'unknown','Compensation amount is unspecified.'
    if q & {'missing','checklist','ready','incomplete'}:
        return 'check_fields',check_fields({x.strip().lower() for x in present})
    hits = retrieve(question)
    if not hits:
        return 'unknown','No confident match. Ask one topic at a time or check the original source.'
    key = hits[0]
    source,_,answer = docs[key]
    return key,answer+' ['+source+']'

def model_loop(question,present,model,chat):
    """Optional local model. Only trusted tool outputs can become answers."""
    messages = [dict(role='system',content='Return JSON only. Choose {"tool":"search","query":"short keywords"} or {"tool":"check_fields"} then {"tool":"finish","index":0} selecting a zero-based observation. Never submit anything.'),
                dict(role='user',content=question)]
    observations = []
    for _ in range(4):
        raw = chat(model,messages)
        action = json.loads(raw)
        tool = action['tool']
        if tool == 'finish':
            i = action['index']
            if type(i) is int and 0 <= i < len(observations):
                return observations[i]
            break
        if tool == 'check_fields':
            result = run('checklist',present)
        elif tool == 'search':
            result = run(action['query'],present)
        else:
            break
        observations.append(result)
        messages.extend([dict(role='assistant',content=raw),dict(role='user',content=json.dumps(result))])
    return run(question,present)

def local_chat(model,messages):
    data = json.dumps(dict(model=model,messages=messages,temperature=0)).encode()
    req = urllib.request.Request('http://127.0.0.1:11434/v1/chat/completions',data,{'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=60) as response:
        return json.load(response)['choices'][0]['message']['content']

if __name__ == '__main__':
    print('ApplyCheck | Topmate • Type quit to exit. Enter labels only, never personal values.')
    present = input('Completed fields, comma separated (Enter to skip): ').split(',')
    while True:
        question = input('Ask > ').strip()
        if question.lower() in ('quit','exit'):
            break
        result = run(question,present)
        if len(sys.argv)>1 and result[0] not in ('blocked','unknown','check_fields'):
            try:
                result = model_loop(question,present,sys.argv[1],local_chat)
            except (OSError,ValueError,KeyError,TypeError,IndexError):
                print('Local model unavailable or invalid response. Using offline search.')
        print(*result,sep=' | ')
