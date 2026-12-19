"""Arena de Ideias • Python 3.9+. Local coordinator, no model or network calls."""
import argparse, json, math, os, random, re, secrets, sqlite3, sys, unicodedata

from collections import Counter

VERSION = '4.2.1'
UPDATED = '2026-12-19'

# These are starting constraints, never the semantic clusters used for scoring.
SCHOOLS = {
    'Convencional': (
        'Aplique um procedimento padrão já testável.',
        'Parta de registros existentes e reconcilie duas fontes.',
        'Proponha uma inspeção manual independente.',
        'Use uma regra de integridade na origem.',
        'Compare com um padrão de referência.',
        'Escolha um processo de aprovação em duas etapas.',
        'Use rastreabilidade ponta a ponta.',
        'Parta de um fluxo de exceções já conhecido.'),
    'Simplificação': (
        'Elimine um intermediário e uma etapa de conferência.',
        'Use uma única operação local, sem novo serviço.',
        'Evite armazenar os dados brutos.',
        'Torne o erro impossível por construção, sem revisão posterior.',
        'Reduza o controle ao menor estado persistente.',
        'Evite intervenção manual no caso comum.',
        'Remova dependência de sincronização de relógios.',
        'Dispense qualquer interface adicional.'),
    'Disruptiva': (
        'Troque a autoridade central por validação distribuída.',
        'Substitua a inspeção posterior por uma permissão consumível.',
        'Mude a unidade de controle e não apenas sua interface.',
        'Resolva sem revelar identificadores individuais ao verificador.',
        'Use uma barreira física ou lógica em vez de uma regra escrita.',
        'Substitua a coleta passiva por uma prova ativa.',
        'Desloque a decisão para a borda do sistema.',
        'Inverta quem emite e quem confere a evidência.'),
    'Inversão': (
        'Parta de uma fraude que passaria na checagem óbvia e impeça-a.',
        'Presuma que os rótulos mentem; não os use como prova.',
        'Comece pelo resultado e reconstrua a cadeia de causas.',
        'Pergunte qual informação ausente tornaria a conclusão impossível.',
        'Comece pela pior falha silenciosa.',
        'Remova o ator mais confiável e recupere a garantia.',
        'Assuma que a mesma operação será repetida acidentalmente.',
        'Elimine a necessidade do principal pressuposto.'),
    'Interdisciplinar': (
        'Transfira um mecanismo de votação secreta, não a metáfora.',
        'Adapte uma regra de conservação da contabilidade.',
        'Transfira um mecanismo de controle de acesso a eventos.',
        'Adapte a cadeia de custódia de um arquivo histórico.',
        'Incorpore um mecanismo de revisão editorial.',
        'Adapte um controle de exclusão mútua do trânsito.',
        'Transfira um mecanismo de prevenção de dupla reserva.',
        'Adapte um procedimento de arbitragem esportiva.'),
    'Experimental': (
        'Use um desafio aleatório por participante e tente refutá-lo.',
        'Teste uma propriedade observável sob falha induzida.',
        'Experimente um canal independente de confirmação.',
        'Proponha um ensaio interativo com informação mínima.',
        'Faça um teste diferencial entre duas execuções.',
        'Experimente validação em tempo real.',
        'Proponha um experimento reversível em pequena escala.',
        'Teste uma hipótese de causa comum com controle negativo.'),
}
MAPS = ('mapa','steelman','remapa')
DNA = ('mecanismo','premissa','diferencial','vence_se')
REVISIONS = ('defesa','delphi1','delphi2')
GUARDS = ('guardiao','rechecagem')
SCORED = ('notas','recurso','duelo','comparar')
RISKS = ('consenso','convergencia','falsa_diversidade','abandono','minoria')
GOALS = {48: 12, 24: 8, 12: 6, 6: 4, 3: 3}
DEFAULT = dict(correcao=30, requisitos=25, viabilidade=20, clareza=15, robustez=10)
LEVELS = {'leve':0,'moderada':0.3,'grave':1.5,'fatal':10,'nenhuma':0}
def check(ok, msg):
    if not ok: raise ValueError(msg)

def new(task, pro=False, seed=None, baseline='', weights=None, *, explorador=None, caminhos=None):
    check(isinstance(explorador,str) and explorador.strip(),'informe explorador')
    agent_key(explorador)
    check(isinstance(caminhos,list) and 6<=len(caminhos)<=12 and
          all(isinstance(v,str) and 0<len(v.strip())<=160 for v in caminhos) and
          len({family_key(v) for v in caminhos})==len(caminhos),'informe 6 a 12 caminhos distintos')
    n = 48 if pro else 24
    seed = secrets.randbits(60) if seed is None else seed
    w = DEFAULT if weights is None else weights
    check(isinstance(task,str) and task.strip() and isinstance(baseline,str),'tarefa inválida')
    check(isinstance(w,dict) and len(w) in (4,5) and all(type(x) in (int,float) and x>0 for x in w.values()) and math.isclose(sum(w.values()),100),'pesos inválidos')
    ids = ['C%02d'%(i+1) for i in range(n)]
    cards = {}
    schools=tuple(SCHOOLS)
    for i,slot in enumerate(ids):
        school=schools[i % len(schools)]
        cards[slot]=[school,SCHOOLS[school][i//len(schools)]]
    return dict(version=42,explorador=explorador,caminhos=caminhos,controle=n//4,
                orientacoes={},diversidade={},task=task,baseline=baseline,weights=w,seed=seed,cards=cards,
                alive=ids,stage='proposta',rnd=0,lotes=[],history=[],rows={},pairs={},labels={})

def shuffle(s,items):
    a=list(items)
    random.Random(str(s['seed'])+s['stage']+str(s['rnd'])).shuffle(a)
    return a

def lots(s,rnd):
    # Tie-break draw: fixed by seed and round, so a resumed cut never changes.
    ids=list(s['cards'])
    random.Random(f"{s['seed']}empate{rnd}").shuffle(ids)
    return {k:i for i,k in enumerate(ids)}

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
            y=max(a,key=lambda k:(s['mapa'][k]['familia']!=s['mapa'][x]['familia'],
                                  s['cards'][k][0]!=s['cards'][x][0]))
            a.remove(y)
            rivals[x]=y
            rivals[y]=x
        s['pairs']=rivals
    if stage in MAPS:
        if stage=='steelman':
            a=[k for k in a if k in s['colisoes']]
        s['labels']={'M%02d'%i:k for i,k in enumerate(a,1)}
    if stage=='notas': s['labels']={'P%02d'%i:k for i,k in enumerate(a,1)}
    if stage in GUARDS:
        s['labels']={'G%02d'%i:k for i,k in enumerate(a,1)}
    if stage in ('minoritaria','recurso'):
        s['labels']={'R%02d'%i:k for i,k in enumerate(shuffle(s,s['pendencia']),1)}
    if stage in ('duelo','comparar'):
        choices=['individual','sintese'] if stage=='duelo' else ['original',s['escolha']]
        s['labels']=dict(zip('XY',shuffle(s,choices)))

def targets(s):
    phase=s['stage']
    if phase in ('fim','bloqueada'): return []
    if s['labels']: return list(s['labels'])
    if phase=='diferenciar': return s['risco']
    if phase=='divergencia': return s['repetidas']
    if phase in ('sintese','auditoria','correcao'): return ['final']
    return s['alive']

FIELDS={'steelman':'auditor familia mecanismo steelman evidencia condicao diferenca',
        'mapa':'auditor familia mecanismo','remapa':'auditor familia mecanismo',
        'divergencia':'origem tese premissa teste motivo mecanismo diferencial vence_se',
        'proposta':'origem tese premissa teste mecanismo diferencial vence_se',
        'critica':'revisor steelman evidencia condicao objecao teste gravidade foco',
        'defesa':'autor resposta revisao','delphi1':'autor parecer revisao','delphi2':'autor parecer revisao',
        'guardiao':'auditor familia mecanismo diagnostico','rechecagem':'auditor familia mecanismo diagnostico',
        'diferenciar':'autor revisao motivo',
        'minoritaria':'revisor steelman evidencia condicao fundamento',
        'notas':'juiz evidencia gravidade','recurso':'juiz evidencia gravidade',
        'duelo':'juiz evidencia gravidade','comparar':'juiz evidencia gravidade',
        'sintese':'texto resgate','auditoria':'auditor risco teste','correcao':'texto verificacao'}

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
    check(s.get('version')==42 and 'lotes' in s,'base anterior à 4.2: consulte status/export e inicie uma nova base')

def check_authors(rows):
    # Validate the whole collection before storing any part of this batch.
    seen={}
    for slot,row in rows.items():
        check(row.get('isolado') is True,'contexto isolado obrigatório: '+slot)
        key=agent_key(row['origem'])
        check(key not in seen,f'agente repetido: {seen.get(key)} e {slot}')
        seen[key]=slot

def family_key(label):
    return ' '.join(unicodedata.normalize('NFKC',label).casefold().split())

def guidance(s,ids):
    # Provisional signals are coordinator tags, never the blind families.
    routes=s['caminhos']
    counts=Counter(v['via'] for v in s['rows'].values())
    total=len(s['rows'])
    hot=[routes[j] for j in range(len(routes)) if 4*counts[j]>total]
    result={}
    for k in ids:
        if k in s['alive'][:s['controle']]:
            result[k]={'controle':True}
            continue
        j=min(range(len(routes)),key=lambda i:(counts[i],i))
        counts[j]+=1
        result[k]=dict(controle=False,escola=s['cards'][k][0],restricao=s['cards'][k][1],
                       explorar=routes[j],evitar=hot.copy())
    return result

def diversity(rows):
    counts=Counter(r['familia'] for r in rows.values())
    viable=Counter(r['familia'] for r in rows.values() if r['viavel'])
    n=len(rows)
    peak=max(counts.values(),default=0)
    return dict(concentracao=round(100*peak/n,2) if n else None,
                efetiva=round(n*n/sum(v*v for v in counts.values()),3) if n else None,
                faixa=('obrigatoria' if 5*peak>2*n else 'atencao' if 4*peak>n else 'saudavel') if n else None,
                propostas=len(rows), familias=len(counts), distribuicao=dict(sorted(counts.items())),
                maior=max(counts.values(),default=0), pares_iguais=sum(n*(n-1)//2 for n in counts.values()),
                viaveis=sum(viable.values()), familias_viaveis=len(viable))

def public_text(row):
    return {k:row[k] for k in ('tese','premissa','teste')}

def check_map(s,rows):
    authors={agent_key(r['origem']) for r in past(s,'proposta').values()}
    auditors=set()
    assigned={}
    for code,row in rows.items():
        key=agent_key(row['auditor'])
        check(key not in authors and key!=agent_key(s['explorador']),'auditor não pode ser autor ou explorador')
        if s['stage']=='steelman':
            check(key!=agent_key(next(iter(s['mapa'].values()))['auditor']),'Steelman exige outro revisor')
        if s['stage']=='remapa':
            check(key not in {agent_key(v['origem']) for v in past(s,'divergencia').values()},
                  'revisor de divergência não pode julgar a revisão')
        auditors.add(key)
        check(type(row.get('viavel')) is bool,'informe viavel')
        check(type(row.get('forca')) in (int,float) and 0<=row['forca']<=10,'forca deve estar em 0–10')
        label=family_key(row['familia'])
        check(0<len(label)<=80,'família inválida')
        if s['stage']=='steelman':
            untouched={m['familia'] for k,m in s['mapa'].items() if k not in s['colisoes']}
            check(label not in untouched,'não agrupe com uma proposta sem Steelman')
        slot=s['labels'][code]
        text=family_key(s['ativas'][slot]['tese'])
        check(assigned.setdefault(text,label)==label,'teses idênticas exigem a mesma família')
        if s['stage']=='remapa' and (slot not in s['repetidas'] or
                text==family_key(past(s,'proposta')[slot]['tese'])):
            check(label==s['mapa'][slot]['familia'],'mantenha a taxonomia das propostas inalteradas')
    check(len(auditors)==1,'use um só auditor por mapa')

def finish_map(s):
    mapped={s['labels'][k]:dict(r,familia=family_key(r['familia'])) for k,r in s['rows'].items()}
    report=s['diversidade']
    if s['stage']=='mapa':
        s['mapa']=mapped
        report['inicial']=diversity(mapped)
        counts=Counter(m['familia'] for m in mapped.values())
        s['colisoes']=[k for k,m in mapped.items() if counts[m['familia']]>1]
        report['steelmans']=0
        if s['colisoes']:
            begin(s,'steelman')
            return
    if s['stage']=='steelman':
        # Re-evaluate the whole group, including its potential representative.
        report['steelmans']=len(mapped)
        mapped={**s['mapa'],**mapped}
        s['mapa']=mapped
    if s['stage']!='remapa':
        report['apos_steelman']=diversity(mapped)
        # Keep the strongest viable representative. No family count target.
        keep={}
        draw=lots(s,s['rnd'])
        for slot in sorted(mapped,key=lambda x:(not mapped[x]['viavel'],-mapped[x]['forca'],draw[x])):
            keep.setdefault(mapped[slot]['familia'],slot)
        s['repetidas']=[x for x in s['alive'] if x not in keep.values()]
        report['encaminhadas']=len(s['repetidas'])
        if s['repetidas']:
            begin(s,'divergencia')
            return
    accepted=[]
    if s['repetidas']:
        originals=past(s,'proposta')
        counts=Counter(r['familia'] for r in s['mapa'].values())
        draw=lots(s,s['rnd'])
        for x in sorted(s['repetidas'],key=lambda k:(-mapped[k]['forca'],draw[k])):
            old=s['mapa'][x]
            new=mapped[x]
            # Do not move congestion from one family to another.
            if (new['viavel'] and new['familia']!=old['familia']
                    and counts[new['familia']]+1<counts[old['familia']]
                    and (not old['viavel'] or new['forca']>=old['forca']-1)
                    and family_key(s['ativas'][x]['tese'])!=family_key(originals[x]['tese'])):
                accepted.append(x)
                counts[new['familia']]+=1
                counts[old['familia']]-=1
            else:
                mapped[x]=old
                s['ativas'][x]=public_text(originals[x])
        # Unchanged representatives do not get extra chances to change the result.
        for x in set(mapped)-set(s['repetidas']):
            mapped[x]=s['mapa'][x]
    s['mapa']=mapped
    report.update(aceitas=len(accepted),final=diversity(mapped))
    s['substituidas']=accepted
    s['nucleos']=dict(s['dna'])
    for k in accepted:
        mapped[k]['preservado']=False
        s['nucleos'][k]=dna(past(s,'divergencia')[k])
    s['textos']={k:v['tese'] for k,v in s['ativas'].items()}
    s['familias_iniciais']={k:v['familia'] for k,v in mapped.items()}
    report.update(meta=GOALS[len(mapped)],revisoes=[])
    begin(s,'critica')

def dna(row):
    return {f:row[f] for f in DNA}

def panel(s,stage,field):
    return {agent_key(v[field]) for h in s['history'] if h['stage'] in stage
            for v in h['rows'].values()}

def validate_round(s,rows):
    # All checks run before mutation, including across partial batches.
    phase=s['stage']
    if phase in REVISIONS or phase=='diferenciar':
        authors=past(s,'proposta')
        for k,v in rows.items():
            check(agent_key(v['autor'])==agent_key(authors[k]['origem']),'revisão exige o próprio autor')
            if 'motivo' in v:
                check(isinstance(v['motivo'],str) and v['motivo'].strip(),'justifique a mudança')
        return
    if phase not in GUARDS+SCORED+('critica','minoritaria','auditoria'):
        return
    field=('juiz' if phase in SCORED else 'auditor' if phase in GUARDS+('auditoria',) else 'revisor')
    actors={agent_key(v[field]) for v in rows.values()}
    authors=panel(s,('proposta','divergencia'),'origem') | {agent_key(s['explorador'])}
    maps=panel(s,MAPS,'auditor')
    critics=panel(s,('critica',),'revisor')
    judges=panel(s,SCORED,'juiz')
    defenders=panel(s,('minoritaria',),'revisor')
    guard=panel(s,GUARDS,'auditor')
    excluded=authors | maps
    if phase not in GUARDS: excluded |= guard
    if phase!='critica': excluded |= critics
    if phase!='minoritaria': excluded |= defenders
    excluded |= judges
    check(not actors & excluded,'papel exige agente independente: '+phase)
    if phase!='critica':
        check(len(actors)==1,'use um único avaliador nesta etapa')
    if phase=='auditoria':
        for c in rows['final']['compreensao']:
            if c['modo']=='agente_isolado':
                check(agent_key(c['avaliador']) not in (excluded|actors),
                      'leitor sem participação no torneio')
    if phase=='critica':
        for k,v in rows.items():
            check(v['foco'] in s['weights'],'foco fora da rubrica')
            check(v.get('neutra') is True,'confirme a revisão neutra da crítica')
            msg=family_key(v['objecao']+' '+v['teste'])
            # Critics only see C IDs. Other codes need context: p95 and G20 are ordinary words.
            named=[c for c in re.findall(r'\bc\d{2}\b',msg) if c.upper() in s['cards']]
            named+=re.findall(r'\b(?:propostas?|fichas?|vagas?|rival|rivais|candidat[ao]s?|competidor(?:a|as|es)?)'
                              r'\s+([mpgr]\d{2})\b',msg)
            check(not named,'crítica identifica proposta: descreva a falha sem citar '+', '.join(named).upper())
            check(not re.search(r'\b(copie|imite|replique|adote)\b|como (?:o |a )?rival',msg),
                  'crítica prescreve solução')
            check(len(v['steelman'].strip())<8 or family_key(v['steelman']) not in msg,
                  'não envie o Steelman na crítica')
            check(all(family_key(t) not in msg for x,t in s['textos'].items()
                      if x!=s['pairs'][k] and len(t.strip())>=8),'crítica expõe outra solução')
    if phase=='minoritaria':
        check(all(type(v.get('subestimada')) is bool for v in rows.values()),'informe subestimada')
    if phase in ('duelo','comparar') and len(rows)==2:
        texts=[s['opcoes'][k].strip() for k in s['labels'].values()]
        if texts[0]==texts[1]:
            check(len({(grade(s,v),v['gravidade']=='fatal') for v in rows.values()})==1,
                  'textos iguais exigem julgamento igual')
    if phase in GUARDS:
        check(not guard or actors==guard,'mantenha o Guardião independente desta edição')
        seen={}
        mechanisms={}
        for code,v in rows.items():
            k=s['labels'][code]
            fam=family_key(v['familia'])
            check(0<len(fam)<=80,'família inválida')
            check(type(v.get('viavel')) is bool and type(v.get('preservado')) is bool,
                  'informe viavel e preservado')
            flags=v.get('alertas')
            check(isinstance(flags,list) and all(f in RISKS for f in flags),'alertas inválidos')
            mech=family_key(v['mecanismo'])
            check(mechanisms.setdefault(mech,fam)==fam,'mesmo mecanismo não cria outra família')
            text=family_key(s['rascunhos'][k]['revisao'])
            check(seen.setdefault(text,fam)==fam,'revisões idênticas exigem a mesma família')
            if text==family_key(s['textos'][k]):
                check(fam==s['mapa'][k]['familia'],'texto inalterado não troca de família')
            if phase=='rechecagem':
                previous=past(s,s['revisao'])[k]['revisao']
                if text==family_key(previous):
                    check(fam==s['primeiro_mapa'][k]['familia'],'não reclassifique sem nova revisão')

def stage_rows(s):
    return {s['labels'][c]:v for c,v in s['rows'].items()}

def drift(before,after,ids):
    # Count only pairs which were distinct among these same surviving entries.
    def pairs(m):
        return {(a,b) for i,a in enumerate(ids) for b in ids[i+1:]
                if m[a]['familia']!=m[b]['familia']}
    distinct=pairs(before)
    merged=sorted(distinct-pairs(after))
    return dict(pares_distintos=len(distinct),novas_fusoes=[list(pair) for pair in merged],
                convergencia_pct=round(100*len(merged)/len(distinct),2) if distinct else None)

def audit_revision(s):
    ids=s['alive']
    prev={k:s['mapa'][k] for k in ids}
    fresh={k:dict(v,familia=family_key(v['familia'])) for k,v in stage_rows(s).items()}
    initial=drift(prev,fresh,ids)
    def lacks_reason(k):
        return (fresh[k]['familia']!=prev[k]['familia'] or
                (not fresh[k]['preservado'] and prev[k].get('preservado',True))) and not s['rascunhos'][k].get('motivo')
    if s['stage']=='guardiao':
        affected={k for pair in initial['novas_fusoes'] for k in pair
                  if prev[k]['familia']!=fresh[k]['familia']}
        s['risco']=[k for k in ids if k in affected or lacks_reason(k) or
                    set(fresh[k]['alertas']) & {'falsa_diversidade','convergencia','abandono'}]
        s['primeiro_mapa']=fresh
        if s['risco']:
            begin(s,'diferenciar')
            return
    # One attempt only. Keep the previous version if an unexplained change persists.
    reverted=[]
    for k in ids:
        if lacks_reason(k) or (k in s['risco'] and not fresh[k]['viavel'] and prev[k]['viavel']):
            fresh[k]=prev[k]
            reverted.append(k)
        else:
            s['textos'][k]=s['rascunhos'][k]['revisao']
    s['mapa'].update(fresh)
    original={k:{'familia':s['familias_iniciais'][k]} for k in ids}
    measures=dict(rodada=s['rnd']+1,etapa=s['revisao'],meta=GOALS.get(len(ids)),
                  antes=diversity(prev),tentativa=drift(prev,s['primeiro_mapa'],ids),
                  depois=diversity(fresh),acumulada=drift(original,fresh,ids),
                  dna_preservado_pct=round(100*sum(v.get('preservado',True) for v in fresh.values())/len(ids),2),
                  diferenciacao=s['risco'],revertidas=reverted,**drift(prev,fresh,ids))
    s['diversidade']['revisoes'].append(measures)
    del s['rascunhos'],s['primeiro_mapa'],s['risco']
    phase=s.pop('revisao')
    begin(s,'delphi1' if phase=='defesa' else
          'delphi2' if phase=='delphi1' and len(s['cards'])==48 else 'notas')

def cut_plan(s,h):
    # The Guardião cannot give points. Appeals are decided by another blind judge.
    rows={h['labels'][c]:v for c,v in h['rows'].items()}
    rows.update(h['ajustes'])
    scores={k:grade(s,v) for k,v in rows.items() if v['gravidade']!='fatal'}
    draw=lots(s,h['rnd'])
    ranked=sorted(scores,key=lambda k:(-scores[k],draw[k]))
    n=len(s['alive'])
    final=n<=3
    quota=min(len(ranked),1 if final else max(3,n//2))
    target=min(quota,GOALS.get(quota,quota))
    family=lambda k:s['mapa'][k]['familia']
    viable=lambda k:s['mapa'][k]['viavel'] and rows[k]['gravidade'] not in ('grave','fatal')
    winners=ranked[:quota]
    rescued=[]
    if not final and winners:
        floor=scores[winners[-1]]-1
        # Prefer strong winners from different confrontations; keep a wildcard.
        direct=[]
        for k in ranked:
            if len(direct)>=quota-1: break
            if s['pairs'][k] not in direct and scores[k]>=floor and (viable(k) or k==ranked[0]):
                direct.append(k)
        winners=direct+[k for k in ranked if k not in direct][:quota-len(direct)]
        winners.sort(key=ranked.index)
        # Replace only a redundant seat, never the merit leader or a lone family.
        for k in ranked:
            if k in winners: continue
            present=Counter(family(x) for x in winners)
            if len(present)>=target or scores[k]<floor: break
            if not viable(k) or family(k) in present: continue
            victim=next((x for x in reversed(winners[1:]) if present[family(x)]>1),None)
            if not victim: break
            winners.remove(victim)
            winners.append(k)
            winners.sort(key=ranked.index)
            rescued.append(k)
    return ranked,scores,winners,rescued,target

def decide(s):
    h=next(h for h in reversed(s['history']) if h['stage']=='notas')
    ranked,scores,winners,rescued,target=cut_plan(s,h)
    family=lambda k:s['mapa'][k]['familia']
    represented={family(k) for k in winners}
    # At least one full Steelman per family that would disappear, before any cut.
    missing={}
    for k in ranked+[x for x in s['alive'] if x not in scores]:
        if family(k) not in represented and family(k) not in h['defendidas']:
            missing.setdefault(family(k),k)
    if missing:
        s['pendencia']=list(missing.values())
        begin(s,'minoritaria')
        return
    h.update(ranking=ranked,scores=scores,meta=target,familias_ativas=len(represented))
    if not ranked:
        begin(s,'bloqueada')
        return
    final=len(s['alive'])<=3 or len(winners)==1
    if not final:
        # Reserve the last seat by merit when no extra family qualifies.
        extra=rescued or winners[-1:]
        h.update(protegidas=rescued,diretos=[k for k in winners if k not in extra],repescagem=extra)
    s['alive']=ranked if final else winners
    h['resgates']=[dict(proposta=k,rodada=h['rnd']+1,contribuicao=item.strip())
                   for label,k in h['labels'].items() if k not in s['alive']
                   for item in h['rows'][label]['aproveitar']]
    if final:
        s['diversidade']['finalistas']=diversity({k:s['mapa'][k] for k in ranked})
        h['familias_ativas']=s['diversidade']['finalistas']['familias']
        s['campea']=ranked[0]
        s['opcoes']={'individual':s['textos'][s['campea']],'original':s['baseline']}
        begin(s,'sintese')
    else:
        s['rnd']+=1
        begin(s,'critica')

def compare(s,h):
    scores={k:grade(s,v) for k,v in stage_rows(s).items() if v['gravidade']!='fatal'}
    tie='individual' if s['stage']=='duelo' else 'original'
    ranking=sorted(scores,key=lambda k:(-scores[k],k!=tie))
    h.update(scores=scores,ranking=ranking)
    if s['stage']=='duelo':
        s['ganho_sintese']=(round(scores['sintese']-scores['individual'],6) if len(scores)==2 else None)
    if not ranking:
        begin(s,'bloqueada')
        return
    s['escolha']=ranking[0]
    begin(s,'comparar' if s['stage']=='duelo' and s['baseline'] else 'auditoria')

def submit(s,batch):
    require_protocol(s)
    phase=s['stage']
    check(isinstance(batch,dict) and batch,'lote vazio')
    for k,v in batch.items():
        check(k in targets(s) and k not in s['rows'],'ID inválido ou duplicado '+k)
        check(isinstance(v,dict) and all(isinstance(v.get(f),str) and v[f].strip() for f in FIELDS[phase].split()),'campos obrigatórios '+k)
        if phase=='proposta' and 'reserva' in v:
            check(isinstance(v['reserva'],str) and v['reserva'].strip(),'reserva vazia')
        if 'gravidade' in FIELDS[phase]: check(v['gravidade'] in LEVELS,'gravidade inválida')
        if phase in SCORED: grade(s,v)
        if phase=='notas':
            picks=v.get('aproveitar')
            check(isinstance(picks,list) and len(picks)<=2 and all(
                isinstance(item,str) and 0<len(item.strip())<=400 for item in picks),
                'aproveitar deve ter de 0 a 2 contribuições de até 400 caracteres')
        if phase=='auditoria':
            check(type(v.get('aprovada')) is bool,'informe aprovada')
            validate_comprehension(v.get('compreensao'))
    validate_round(s,{**s['rows'],**batch})
    if phase in MAPS:
        check_map(s,{**s['rows'],**batch})
    if phase=='divergencia':
        originals=past(s,'proposta')
        authors={agent_key(v['origem']) for v in originals.values()}
        blocked=authors | {agent_key(s['explorador'])}
        blocked.update(agent_key(row['auditor']) for h in s['history'] if h['stage'] in MAPS for row in h['rows'].values())
        for k,v in batch.items():
            if v['origem']!=originals[k]['origem']:
                check(agent_key(v['origem']) not in blocked and v.get('substituto') is True and
                      isinstance(v.get('impedimento'),str) and v['impedimento'].strip(),
                      'use o autor original ou registre a substituição justificada')
    if phase=='proposta':
        check_authors({**s['rows'],**batch})
        expected=proposal_slots(s)
        check(list(batch.keys())==expected[:len(batch)] or set(batch)==set(expected[:len(batch)]),
              'respeite a ordem das vagas e a fronteira do controle')
        for v in batch.values():
            check(agent_key(v['origem'])!=agent_key(s['explorador']),'explorador não ocupa vaga')
            check(type(v.get('via')) is int and -1<=v['via']<len(s['caminhos']),'via fora do mapa')
        ids=expected[:len(batch)]
        s['orientacoes'].update(guidance(s,ids))
        s['lotes'].append(ids)
    s['rows'].update(batch)
    if len(s['rows'])!=len(targets(s)): return
    h=dict(stage=phase,rnd=s['rnd'],rows=s['rows'],labels=s['labels'],pairs=s['pairs'])
    s['history'].append(h)
    if phase=='proposta':
        s['dna']={k:dna(r) for k,r in s['rows'].items()}
        s['ativas']={k:public_text(r) for k,r in s['rows'].items()}
        begin(s,'mapa')
    elif phase in MAPS:
        finish_map(s)
    elif phase=='divergencia':
        s['ativas'].update({k:public_text(r) for k,r in s['rows'].items()})
        begin(s,'remapa')
    elif phase=='critica':
        begin(s,'defesa')
    elif phase in REVISIONS:
        s['rascunhos']=dict(s['rows'])
        s['revisao']=phase
        begin(s,'guardiao')
    elif phase=='diferenciar':
        s['rascunhos'].update(s['rows'])
        begin(s,'rechecagem')
    elif phase in GUARDS:
        audit_revision(s)
    elif phase=='notas':
        h.update(ajustes={},defendidas=[])
        decide(s)
    elif phase=='minoritaria':
        cut=next(x for x in reversed(s['history']) if x['stage']=='notas')
        rows=stage_rows(s)
        cut['defendidas'].extend(s['mapa'][k]['familia'] for k in rows)
        eligible=cut_plan(s,cut)[1]
        s['pendencia']=[k for k,v in rows.items() if v['subestimada'] and k in eligible]
        if s['pendencia']: begin(s,'recurso')
        else: decide(s)
    elif phase=='recurso':
        cut=next(x for x in reversed(s['history']) if x['stage']=='notas')
        cut['ajustes'].update(stage_rows(s))
        decide(s)
    elif phase=='sintese':
        s['opcoes']['sintese']=s['rows']['final']['texto']
        begin(s,'duelo')
    elif phase in ('duelo','comparar'):
        compare(s,h)
    elif phase=='correcao':
        s['opcoes'][s['escolha']]=s['rows']['final']['texto']
        begin(s,'duelo' if s['escolha']=='sintese' else 'auditoria')
    elif phase=='auditoria':
        audit=s['rows']['final']
        h['avaliada']=s['escolha']
        results={case['resultado'] for case in audit['compreensao']}
        if not audit['aprovada'] or 'falhou' in results: begin(s,'correcao')
        elif 'inconclusivo' in results: begin(s,'auditoria')
        else:
            s['winner']=s['escolha']
            begin(s,'fim')

def solution(s):
    return s['opcoes'][s['escolha']]

def proposal_slots(s):
    ids=s['alive'][:s['controle']] if len(s['rows'])<s['controle'] else s['alive']
    return [k for k in ids if k not in s['rows']]

def brief(s,limit=None,slot=None):
    require_protocol(s)
    phase=s['stage']
    if limit is not None:
        check(phase=='proposta' and type(limit) is int and limit>0,
              '--lote exige inteiro positivo na etapa proposta')
    pending=[k for k in targets(s) if k not in s['rows']]
    out=dict(etapa=phase,rodada=s['rnd']+1,pendentes=pending,tarefa=s['task'],pesos=s['weights'],
             campos=FIELDS.get(phase,''))
    if slot is not None:
        check(phase in REVISIONS+('diferenciar','critica','divergencia') and slot in pending,
              'vaga inválida ou não pendente')
        pending=[slot]
        out['pendentes']=pending
    elif phase in REVISIONS+('diferenciar',):
        out['acesso']='Consulte next --vaga ID para cada autor, nunca envie o lote inteiro.'
        pending=[]
    if phase=='proposta':
        out.update(lote=len(s['lotes'])+1, faltam=len(pending),
                   regra='Um agente novo por ID; origem = ID da instância, isolado = true.')
        out['campos']+=' isolado via'
        pending=proposal_slots(s)[:limit]
        out['pendentes']=pending
    if phase in SCORED: out['campos']+=' notas'
    if phase in GUARDS:
        out['campos']+=' viavel preservado alertas'
        out['alertas_permitidos']=list(RISKS)
        out['regra']='Audite o mecanismo e o DNA. Preserve a chave se não mudou o mecanismo. Não pontue.'
    if phase=='minoritaria': out['campos']+=' subestimada'
    if phase in REVISIONS: out['opcional']='motivo (obrigatório para trocar o mecanismo)'
    if phase=='critica':
        out['campos']+=' neutra'
        out['regra']='Somente falha e teste neutro. Sem receitas, propostas ou códigos de rivais. foco = chave de pesos.'
    if phase.startswith('delphi'):
        out['feedback']=dict(Counter(v['foco'] for v in past(s,'critica').values()))
        out['regra']='Envie a cada autor apenas sua ficha e a contagem de problemas por critério.'
    if phase=='notas': out['campos']+=' aproveitar'
    if phase=='auditoria': out['campos']+=' aprovada compreensao'
    if phase in MAPS:
        out['campos']+=' viavel forca'
        out['regra']='Agrupe pelo mecanismo causal, não pelos nomes. Uma família por item; viavel booleano e forca 0–10.'
        if phase=='steelman':
            out['regra']='Reconstrua cada opção antes de confirmar duplicação. Registre suporte, condição de vitória e diferença causal. Preserve a chave se não mudar o mecanismo. Não funda com famílias sem revisão.'
        if phase in ('steelman','remapa'):
            out['catalogo']={m['familia']:m['mecanismo'] for m in s['mapa'].values()}
    if phase=='sintese':
        out['campea']=s['campea']
        out['ordem_finalistas']=s['alive'][:]
        out['minoritaria']=[dict(proposta=h['labels'][q],contribuicao=v['steelman'],condicao=v['condicao'])
                            for h in s['history'] if h['stage']=='minoritaria' for q,v in h['rows'].items()]
        out['steelmans_pre_corte']=[]
        if s['colisoes']:
            audit=next(h for h in s['history'] if h['stage']=='steelman')
            out['steelmans_pre_corte']=[dict(proposta=audit['labels'][q],contribuicao=m['steelman'],condicao=m['condicao'])
                                        for q,m in audit['rows'].items()]
        out['originais_resgataveis']=[dict(proposta=k,**public_text(past(s,'proposta')[k]))
                                     for k in s['substituidas']]
        out['resgates']=[item for h in s['history'] for item in h.get('resgates',[])]
    jobs=guidance(s,pending) if phase=='proposta' else {}
    for k in pending:
        if phase=='proposta': continue
        elif phase in MAPS:
            jobs[k]=s['ativas'][s['labels'][k]].copy()
        elif phase=='divergencia':
            jobs[k]=dict(original=s['ativas'][k].copy(),evitar=s['mapa'][k]['mecanismo'],
                         preservar=s['mapa'][k]['steelman'],condicao=s['mapa'][k]['condicao'],
                         saturadas=sorted({m['mecanismo'] for m in s['mapa'].values()
                             if 4*s['diversidade']['apos_steelman']['distribuicao'][m['familia']]>len(s['cards'])}),
                         missao='Mude o mecanismo, não o nome. Preserve requisitos. Sem alternativa defensável, mantenha e justifique.')
        elif phase=='critica':
            jobs[k]=s['textos'][s['pairs'][k]]
        elif phase in REVISIONS or phase=='diferenciar':
            jobs[k]=dict(texto=s['textos'][k],dna=s['dna'][k],nucleo=s['nucleos'][k])
            if phase=='defesa':
                jobs[k]['criticas']=[{f:v[f] for f in ('objecao','teste','gravidade')}
                    for x,v in past(s,'critica').items() if s['pairs'][x]==k]
            if phase=='diferenciar':
                jobs[k].update(tentativa=s['rascunhos'][k]['revisao'],
                               missao='Diferencie sem copiar, retome seu mecanismo ou justifique a mudança.')
        elif phase in GUARDS:
            x=s['labels'][k]
            jobs[k]=dict(dna=s['dna'][x],nucleo=s['nucleos'][x],anterior=s['textos'][x],
                         familia_anterior=s['mapa'][x]['familia'],revisao=s['rascunhos'][x]['revisao'],
                         motivo=s['rascunhos'][x].get('motivo',''))
            if phase=='rechecagem':
                jobs[k]['familia_tentativa']=s['primeiro_mapa'][x]['familia']
                jobs[k]['tentativa']=past(s,s['revisao'])[x]['revisao']
        elif phase=='notas':
            jobs[k]=s['textos'][s['labels'][k]]
        elif phase=='minoritaria':
            x=s['labels'][k]
            jobs[k]=dict(texto=s['textos'][x],dna=s['dna'][x])
        elif phase=='recurso':
            x=s['labels'][k]
            review=s['history'][-1]
            defense=next(v for q,v in review['rows'].items() if review['labels'][q]==x)
            jobs[k]=dict(texto=s['textos'][x],contraprova={f:defense[f] for f in ('steelman','evidencia','condicao')})
        elif phase=='sintese': jobs[k]=[s['textos'][x] for x in s['alive']]
        elif phase=='auditoria': jobs[k]=solution(s)
        elif phase=='correcao': jobs[k]=[solution(s),past(s,'auditoria')[k]]
        elif phase in ('duelo','comparar'): jobs[k]=s['opcoes'][s['labels'][k]]
    if phase=='fim': out['resultado']=solution(s)
    out['trabalhos']=jobs
    return out

def summary(s):
    proposals=next((h['rows'] for h in s['history'] if h['stage']=='proposta'),s['rows'] if s['stage']=='proposta' else {})
    origins=[v['origem'] for v in proposals.values()]
    legacy=s.get('version')!=42 or 'lotes' not in s
    n=len(s['cards'])
    distinct=None if legacy else len({agent_key(o) for o in origins})
    return dict(versao=VERSION,atualizacao=UPDATED,modo=n,recebidas=len(origins),
                diversidade=s.get('diversidade',{}),
                coleta='legado' if legacy else ('completa' if distinct==n else 'parcial'),
                agentes_distintos_declarados=distinct, faltam=None if legacy else n-distinct,
                lotes=None if legacy else [len(ids) for ids in s['lotes']],
                origens_declaradas=sorted(set(origins)),
                locais=origins.count('local'),etapa=s['stage'],ativos=s['alive'],vencedor=s.get('winner'),
                campea=s.get('campea'),ganho_sintese=s.get('ganho_sintese'),
                comparacoes=[dict(etapa=h['stage'],notas=h['scores'],ordem=h['ranking'])
                             for h in s['history'] if h['stage'] in ('duelo','comparar')],
                cortes=[{k:v for k,v in h.items() if k not in ('rows','labels','pairs','resgates','ajustes')}
                        for h in s['history'] if h['stage']=='notas' and 'ranking' in h])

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
    parser.add_argument('--vaga',help='ficha isolada de um único participante em next')
    args=parser.parse_args()
    check(args.vaga is None or args.action=='next','use --vaga somente com next')
    check(args.lote is None or args.action=='next','use --lote somente com next')
    os.umask(0o077)
    if args.action!='init': check(os.path.isfile(args.db),'base ausente')
    data=json.load(sys.stdin,object_pairs_hook=unique) if args.action in ('init','submit') else None
    with sqlite3.connect(args.db) as db:
        db.execute('BEGIN IMMEDIATE')
        if args.action=='init':
            check(isinstance(data,dict),'esperado objeto JSON')
            s=new(data['task'],args.pro,args.seed,data.get('baseline',''),data.get('weights'),
                  explorador=data.get('explorador'),caminhos=data.get('caminhos'))
            db.execute('CREATE TABLE arena (state TEXT NOT NULL)')
            db.execute('INSERT INTO arena VALUES (?)',(json.dumps(s),))
        else:
            s=json.loads(db.execute('SELECT state FROM arena').fetchone()[0])
            if args.action=='submit':
                check(args.stage==str(len(s['history']))+'-'+s['stage'],'etapa incorreta, consulte next')
                submit(s,data)
                db.execute('UPDATE arena SET state=?',(json.dumps(s),))
    result=s if args.action=='export' else brief(s,args.lote,args.vaga) if args.action=='next' else summary(s)
    if args.action!='export': result['token']=str(len(s['history']))+'-'+s['stage']
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__':
    try: main()
    except (ValueError,KeyError,sqlite3.Error,OSError) as exc:
        sys.exit('Arena: '+str(exc))
