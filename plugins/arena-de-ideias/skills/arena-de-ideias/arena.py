"""Arena de Ideias • Python 3.9+. Local coordinator, no model or network calls."""
import argparse, json, math, os, random, re, secrets, sqlite3, sys, unicodedata

VERSION = '3.2.0'
UPDATED = '2026-12-18'

AXES = [
"primeiros princípios|inversão|analogia|dedução|indução|abdução|contrafactual|sistemas|causalidade|atualização bayesiana|custo de oportunidade|segunda ordem|restrições|jogos|pensamento lateral|cenários|premortem|falsificação|decomposição|proporcionalidade|efeitos de rede|incerteza|perspectiva do usuário|evidência histórica|incentivos|otimização|valor esperado|ética|acessibilidade|sensibilidade",
"teste primeiro|esboço e revisão|protótipo mínimo|comparação pareada|auditoria reversa|mapa de dependências|experimento controlado|pesquisa e síntese|simulação de falhas|matriz de decisão|entrevista hipotética rotulada|cronologia reversa|modelo de custos|árvore de decisão|validação cruzada|três alternativas|estudo de caso|lista de requisitos|piloto por etapas|revisão de literatura",
"simplificar|maximizar precisão|reduzir custo|ganhar tempo|otimizar conversão|minimizar arrependimento|aumentar robustez|preservar opções|reduzir manutenção|evitar dependência|maximizar aprendizado|diferenciar|ampliar inclusão|proteger privacidade|escalar|facilitar adoção|reduzir desperdício|evitar erro humano|aumentar clareza|maximizar reversibilidade",
"prazo curto|orçamento restrito|falha de fornecedor|demanda baixa|alta demanda|dados incompletos|usuário iniciante|mudança externa|equipe pequena|cenário base"]
AXES = [a.split('|') for a in AXES]
GROUPS = ['estratégia','evidência','execução','criação','defesa','pessoas']
DEFAULT = dict(correcao=30, requisitos=25, viabilidade=20, clareza=15, robustez=10)
LEVELS = {'leve':0,'moderada':0.3,'grave':1.5,'fatal':10,'nenhuma':0}
def check(ok, msg):
    if not ok: raise ValueError(msg)

def new(task, pro=False, seed=None, baseline='', weights=None):
    n = 48 if pro else 24
    seed = secrets.randbits(60) if seed is None else seed
    rng = random.Random(seed)
    w = DEFAULT if weights is None else weights
    check(isinstance(task,str) and task.strip() and isinstance(baseline,str),'tarefa inválida')
    check(isinstance(w,dict) and len(w) in (4,5) and all(type(x) in (int,float) and x>0 for x in w.values()) and math.isclose(sum(w.values()),100),'pesos inválidos')
    ids = ['C%02d'%(i+1) for i in range(n)]
    cards = {}
    while len(cards)<n:
        columns = [rng.sample(a,len(a)) for a in AXES]
        for i in range(30):
            card = [a[i%len(a)] for a in columns]
            if not any(v[1:]==card for v in cards.values()):
                cards[ids[len(cards)]]=[GROUPS[len(cards)%6]]+card
            if len(cards)==n: break
    return dict(version=3,task=task,baseline=baseline,weights=w,seed=seed,cards=cards,
                alive=ids,stage='proposta',rnd=0,lotes=[],history=[],rows={},pairs={},labels={})

def shuffle(s,items):
    a=list(items)
    random.Random(str(s['seed'])+s['stage']+str(s['rnd'])).shuffle(a)
    return a

def begin(s,stage):
    s.update(stage=stage,rows={},labels={})
    a=shuffle(s,s['alive'])
    if stage=='critica':
        rivals={}
        if len(a)%2:
            rivals=dict(zip(a,a[1:]+a[:1]))
            a=[]
        while len(a)>1:
            x=a.pop()
            y=max(a,key=lambda k:(s['cards'][k][0]!=s['cards'][x][0],s['cards'][k][1]!=s['cards'][x][1]))
            a.remove(y)
            rivals[x]=y
            rivals[y]=x
        s['pairs']=rivals
    if stage=='notas': s['labels']={'P%02d'%i:k for i,k in enumerate(a,1)}
    if stage=='comparar': s['labels']=dict(zip('XY',shuffle(s,['original','sintese'])))

def targets(s):
    phase=s['stage']
    if phase in ('fim','bloqueada'): return []
    if s['labels']: return list(s['labels'])
    if phase in ('sintese','auditoria','correcao'): return ['final']
    return s['alive']

FIELDS={'proposta':'origem tese premissa teste','critica':'steelman evidencia objecao gravidade',
        'defesa':'resposta revisao','delphi1':'parecer revisao','delphi2':'parecer revisao',
        'notas':'juiz evidencia gravidade','sintese':'texto resgate','auditoria':'auditor risco teste',
        'correcao':'texto verificacao','comparar':'juiz evidencia gravidade'}
def grade(s,row):
    scores=row.get('notas')
    check(isinstance(scores,dict) and scores.keys()==s['weights'].keys(),'critérios incompletos')
    check(all(type(v) in (int,float) and 0<=v<=10 for v in scores.values()),'nota fora de 0–10')
    total=sum(v*s['weights'][k] for k,v in scores.items())/100
    return round(max(0,total-LEVELS[row['gravidade']]),6)

def past(s,phase):
    return next(h['rows'] for h in reversed(s['history']) if h['stage']==phase)

def validate_comprehension(cases):
    check(isinstance(cases,list) and cases,'informe compreensao: lista de testes')
    for case in cases:
        check(isinstance(case,dict) and all(isinstance(case.get(k),str) and case[k].strip()
              for k in ('avaliador','tarefa','evidencia')),'teste de compreensão sem avaliador, tarefa ou evidência')
        check(case.get('modo') in ('agente_isolado','pessoa','local'),'modo de compreensão inválido')
        check(case.get('resultado') in ('passou','falhou','inconclusivo'),'resultado de compreensão inválido')
        check(case['modo']!='local' or case['resultado']!='passou','revisão local não comprova teste às cegas')

def agent_key(value):
    # Compare canonical instance IDs, not aliases or proposal labels.
    key=unicodedata.normalize('NFKC',value).strip().casefold()
    parts=re.findall(r'[^\W_]+',key)
    check(parts and all(c.isprintable() and not c.isspace() for c in key)
          and not any(c in key for c in '<>{}[]')
          and not re.fullmatch(r'/?(?:root|c[0-9]+|p[0-9]+)',key)
          and not any(re.fullmatch(r'(?:local|simulad[oa]|simula[cç][aã]o|simulated|simulation|'
                                   r'sim|coordenador|coordinator|self|unknown|null|none|placeholder)\d*',part)
                      for part in parts),
          'origem inválida: use o ID real do agente, não simulação ou ID da proposta')
    return key

def require_protocol(s):
    check('lotes' in s,'base anterior à 3.2: consulte status/export e inicie uma nova base')

def check_authors(rows):
    # Validate the whole collection before storing any part of this batch.
    seen={}
    for slot,row in rows.items():
        check(row.get('isolado') is True,'contexto isolado obrigatório: '+slot)
        key=agent_key(row['origem'])
        check(key not in seen,f'agente repetido: {seen.get(key)} e {slot}')
        seen[key]=slot

def submit(s,batch):
    require_protocol(s)
    phase=s['stage']
    check(isinstance(batch,dict) and batch,'lote vazio')
    for k,v in batch.items():
        check(k in targets(s) and k not in s['rows'],'ID inválido ou duplicado '+k)
        check(isinstance(v,dict) and all(isinstance(v.get(f),str) and v[f].strip() for f in FIELDS[phase].split()),'campos obrigatórios '+k)
        if 'gravidade' in FIELDS[phase]: check(v['gravidade'] in LEVELS,'gravidade inválida')
        if phase in ('notas','comparar'): grade(s,v)
        if phase=='notas':
            picks=v.get('aproveitar')
            check(isinstance(picks,list) and len(picks)<=2 and all(
                isinstance(item,str) and 0<len(item.strip())<=400 for item in picks),
                'aproveitar deve ter de 0 a 2 contribuições de até 400 caracteres')
        if phase=='auditoria':
            check(type(v.get('aprovada')) is bool,'informe aprovada')
            validate_comprehension(v.get('compreensao'))
    if phase=='proposta':
        check_authors({**s['rows'],**batch})
        s['lotes'].append(list(batch))
    s['rows'].update(batch)
    if len(s['rows'])!=len(targets(s)): return
    h=dict(stage=phase,rnd=s['rnd'],rows=s['rows'],labels=s['labels'],pairs=s['pairs'])
    s['history'].append(h)
    if phase in ('proposta','critica','defesa','delphi1','delphi2'):
        begin(s,{'proposta':'critica','critica':'defesa','defesa':'delphi1',
                 'delphi1':'delphi2' if len(s['cards'])==48 else 'notas','delphi2':'notas'}[phase])
    elif phase in ('notas','comparar'):
        scores={s['labels'][k]:grade(s,v) for k,v in s['rows'].items() if v['gravidade']!='fatal'}
        ranked=sorted(scores,key=lambda x:(-scores[x],x!='original',x))
        h.update(scores=scores,ranking=ranked)
        if not ranked: begin(s,'bloqueada')
        elif phase=='comparar':
            s['winner']=ranked[0]
            begin(s,'fim')
        elif len(s['alive'])<=3:
            s['alive']=ranked
            begin(s,'sintese')
        else:
            # One spot reserved for the highest ranked remaining candidate.
            quota=max(3,len(s['alive'])//2)
            winners=[]
            for x in ranked:
                if s['pairs'][x] not in winners and len(winners)<quota-1: winners.append(x)
            extra=[x for x in ranked if x not in winners][:quota-len(winners)]
            h.update(diretos=winners,repescagem=extra)
            s['alive']=winners+extra
            s['rnd']+=1
            begin(s,'critica' if len(s['alive'])>1 else 'sintese')
        if phase=='notas' and ranked:
            h['resgates']=[dict(proposta=proposal, rodada=h['rnd']+1, contribuicao=item.strip())
                           for label,proposal in h['labels'].items() if proposal not in s['alive']
                           for item in h['rows'][label].get('aproveitar',[])]
    elif phase in ('sintese','correcao'): begin(s,'auditoria')
    elif phase=='auditoria':
        audit=s['rows']['final']
        results={case['resultado'] for case in audit['compreensao']}
        if not audit['aprovada'] or 'falhou' in results: begin(s,'correcao')
        elif 'inconclusivo' in results: begin(s,'auditoria')
        elif s['baseline']: begin(s,'comparar')
        else:
            s['winner']='sintese'
            begin(s,'fim')

def solution(s):
    return next(h['rows']['final']['texto'] for h in reversed(s['history']) if h['stage'] in ('sintese','correcao'))

def brief(s,limit=None):
    require_protocol(s)
    phase=s['stage']
    if limit is not None:
        check(phase=='proposta' and type(limit) is int and limit>0,
              '--lote exige inteiro positivo na etapa proposta')
    pending=[k for k in targets(s) if k not in s['rows']]
    out=dict(etapa=phase,rodada=s['rnd']+1,pendentes=pending,tarefa=s['task'],pesos=s['weights'],
             campos=FIELDS.get(phase,''))
    if phase=='proposta':
        out.update(lote=len(s['lotes'])+1, faltam=len(pending),
                   regra='Um agente novo por ID; origem = ID da instância, isolado = true.')
        out['campos']+=' isolado'
        pending=pending[:limit]
        out['pendentes']=pending
    if phase in ('notas','comparar'): out['campos']+=' notas'
    if phase=='notas': out['campos']+=' aproveitar'
    if phase=='auditoria': out['campos']+=' aprovada compreensao'
    if phase=='sintese':
        out['resgates']=[item for h in s['history'] for item in h.get('resgates',[])]
    jobs={}
    for k in pending:
        if phase=='proposta': jobs[k]=s['cards'][k]
        elif phase=='critica':
            x=s['pairs'][k]
            jobs[k]=past(s,'proposta')[x]['tese'] if not s['rnd'] else past(s,'delphi2' if len(s['cards'])==48 else 'delphi1')[x]['revisao']
        elif phase=='defesa':
            jobs[k]=dict(texto=past(s,'proposta')[k]['tese'] if not s['rnd'] else past(s,'delphi2' if len(s['cards'])==48 else 'delphi1')[k]['revisao'],
                         criticas=[v for x,v in past(s,'critica').items() if s['pairs'][x]==k])
        elif phase.startswith('delphi'): jobs[k]=s['history'][-1]['rows'][k]['revisao']
        elif phase=='notas': jobs[k]=s['history'][-1]['rows'][s['labels'][k]]['revisao']
        elif phase=='sintese': jobs[k]=[past(s,'delphi2' if len(s['cards'])==48 else 'delphi1')[x]['revisao'] for x in s['alive']]
        elif phase=='auditoria': jobs[k]=solution(s)
        elif phase=='correcao': jobs[k]=[solution(s),past(s,'auditoria')[k]]
        elif phase=='comparar': jobs[k]=s['baseline'] if s['labels'][k]=='original' else solution(s)
    if phase.startswith('delphi'): out['feedback']=shuffle(s,list(s['history'][-1]['rows'].values()))
    if phase=='fim': out['resultado']=s['baseline'] if s['winner']=='original' else solution(s)
    out['trabalhos']=jobs
    return out

def summary(s):
    proposals=next((h['rows'] for h in s['history'] if h['stage']=='proposta'),s['rows'] if s['stage']=='proposta' else {})
    origins=[v['origem'] for v in proposals.values()]
    legacy='lotes' not in s
    n=len(s['cards'])
    distinct=None if legacy else len({agent_key(o) for o in origins})
    return dict(versao=VERSION,atualizacao=UPDATED,modo=n,recebidas=len(origins),
                coleta='legado' if legacy else ('completa' if distinct==n else 'parcial'),
                agentes_distintos_declarados=distinct, faltam=None if legacy else n-distinct,
                lotes=None if legacy else [len(ids) for ids in s['lotes']],
                origens_declaradas=sorted(set(origins)),
                locais=origins.count('local'),etapa=s['stage'],ativos=s['alive'],vencedor=s.get('winner'),
                cortes=[{k:v for k,v in h.items() if k not in ('rows','labels','pairs','resgates')}
                        for h in s['history'] if 'ranking' in h])

def unique(items):
    obj=dict(items)
    check(len(obj)==len(items),'chave JSON repetida')
    return obj

def main():
    # Keep JSON pipes portable across Windows code pages and UTF-8 terminals.
    if not sys.stdin.isatty():
        sys.stdin.reconfigure(encoding='utf-8-sig')
    if not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding='utf-8')
    if not sys.stderr.isatty():
        sys.stderr.reconfigure(encoding='utf-8', errors='backslashreplace')
    parser=argparse.ArgumentParser()
    parser.add_argument('--version',action='version',version=f'Arena de Ideias {VERSION} | {UPDATED}')
    parser.add_argument('db')
    parser.add_argument('action',choices=['init','next','submit','status','export'])
    parser.add_argument('--pro',action='store_true')
    parser.add_argument('--seed',type=int)
    parser.add_argument('--stage')
    parser.add_argument('--lote',type=int,help='limite de novas propostas exibidas por next')
    args=parser.parse_args()
    check(args.lote is None or args.action=='next','use --lote somente com next')
    os.umask(0o077)
    if args.action!='init': check(os.path.isfile(args.db),'base ausente')
    data=json.load(sys.stdin,object_pairs_hook=unique) if args.action in ('init','submit') else None
    with sqlite3.connect(args.db) as db:
        db.execute('BEGIN IMMEDIATE')
        if args.action=='init':
            check(isinstance(data,dict),'esperado objeto JSON')
            s=new(data['task'],args.pro,args.seed,data.get('baseline',''),data.get('weights'))
            db.execute('CREATE TABLE arena (state TEXT NOT NULL)')
            db.execute('INSERT INTO arena VALUES (?)',(json.dumps(s),))
        else:
            s=json.loads(db.execute('SELECT state FROM arena').fetchone()[0])
            if args.action=='submit':
                check(args.stage==str(len(s['history']))+'-'+s['stage'],'etapa incorreta, consulte next')
                submit(s,data)
                db.execute('UPDATE arena SET state=?',(json.dumps(s),))
    result=s if args.action=='export' else brief(s,args.lote) if args.action=='next' else summary(s)
    if args.action!='export': result['token']=str(len(s['history']))+'-'+s['stage']
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__':
    try: main()
    except (ValueError,KeyError,sqlite3.Error,OSError) as exc:
        sys.exit('Arena: '+str(exc))
