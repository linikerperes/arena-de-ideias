"""Arena de Ideias • Python 3.9+. Local coordinator, no model or network calls."""
import argparse, json, math, os, random, re, secrets, sqlite3, sys, unicodedata

from collections import Counter

VERSION = '4.1.0'
UPDATED = '2026-12-18'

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
    return dict(version=41,explorador=explorador,caminhos=caminhos,controle=n//4,
                orientacoes={},diversidade={},task=task,baseline=baseline,weights=w,seed=seed,cards=cards,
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
    if stage=='comparar': s['labels']=dict(zip('XY',shuffle(s,['original','sintese'])))

def targets(s):
    phase=s['stage']
    if phase in ('fim','bloqueada'): return []
    if s['labels']: return list(s['labels'])
    if phase=='divergencia': return s['repetidas']
    if phase in ('sintese','auditoria','correcao'): return ['final']
    return s['alive']

FIELDS={'steelman':'auditor familia mecanismo steelman evidencia condicao diferenca',
        'mapa':'auditor familia mecanismo','remapa':'auditor familia mecanismo',
        'divergencia':'origem tese premissa teste motivo',
        'proposta':'origem tese premissa teste','critica':'steelman evidencia condicao objecao teste gravidade',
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
    check(s.get('version')==41 and 'lotes' in s,'base anterior à 4.1: consulte status/export e inicie uma nova base')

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
        for slot in sorted(mapped,key=lambda x:(not mapped[x]['viavel'],-mapped[x]['forca'],x)):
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
        for x in sorted(s['repetidas'],key=lambda k:(-mapped[k]['forca'],k)):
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
    begin(s,'critica')

def protect_families(s,ranked,scores,quota):
    # At most half of early places; never rescue a fatal or distant candidate.
    if len(s['alive'])<=6:
        return []
    floor=scores[ranked[min(len(ranked),quota)-1]]-1
    leaders={}
    for x in ranked:
        m=s['mapa'][x]
        if m['viavel'] and scores[x]>=floor:
            leaders.setdefault(m['familia'],x)
    return list(leaders.values())[:quota//2]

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
        if phase in ('notas','comparar'): grade(s,v)
        if phase=='notas':
            picks=v.get('aproveitar')
            check(isinstance(picks,list) and len(picks)<=2 and all(
                isinstance(item,str) and 0<len(item.strip())<=400 for item in picks),
                'aproveitar deve ter de 0 a 2 contribuições de até 400 caracteres')
        if phase=='auditoria':
            check(type(v.get('aprovada')) is bool,'informe aprovada')
            validate_comprehension(v.get('compreensao'))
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
        s['ativas']={k:public_text(r) for k,r in s['rows'].items()}
        begin(s,'mapa')
    elif phase in MAPS:
        finish_map(s)
    elif phase=='divergencia':
        s['ativas'].update({k:public_text(r) for k,r in s['rows'].items()})
        begin(s,'remapa')
    elif phase in ('critica','defesa','delphi1','delphi2'):
        begin(s,{'critica':'defesa','defesa':'delphi1',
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
            protected=protect_families(s,ranked,scores,quota)
            winners=protected.copy()
            h['protegidas']=protected
            for x in ranked:
                if x not in winners and s['pairs'][x] not in winners and len(winners)<quota-1: winners.append(x)
            extra=[x for x in ranked if x not in winners][:quota-len(winners)]
            h.update(diretos=winners,repescagem=extra)
            s['alive']=winners+extra
            s['rnd']+=1
            begin(s,'critica' if len(s['alive'])>1 else 'sintese')
        if phase=='notas' and ranked:
            h['familias_ativas']=len({s['mapa'][x]['familia'] for x in s['alive']})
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

def proposal_slots(s):
    ids=s['alive'][:s['controle']] if len(s['rows'])<s['controle'] else s['alive']
    return [k for k in ids if k not in s['rows']]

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
        out['campos']+=' isolado via'
        pending=proposal_slots(s)[:limit]
        out['pendentes']=pending
    if phase in ('notas','comparar'): out['campos']+=' notas'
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
            x=s['pairs'][k]
            jobs[k]=s['ativas'][x]['tese'] if not s['rnd'] else past(s,'delphi2' if len(s['cards'])==48 else 'delphi1')[x]['revisao']
        elif phase=='defesa':
            jobs[k]=dict(texto=s['ativas'][k]['tese'] if not s['rnd'] else past(s,'delphi2' if len(s['cards'])==48 else 'delphi1')[k]['revisao'],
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
    legacy=s.get('version')!=41 or 'lotes' not in s
    n=len(s['cards'])
    distinct=None if legacy else len({agent_key(o) for o in origins})
    return dict(versao=VERSION,atualizacao=UPDATED,modo=n,recebidas=len(origins),
                diversidade=s.get('diversidade',{}),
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
    result=s if args.action=='export' else brief(s,args.lote) if args.action=='next' else summary(s)
    if args.action!='export': result['token']=str(len(s['history']))+'-'+s['stage']
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__':
    try: main()
    except (ValueError,KeyError,sqlite3.Error,OSError) as exc:
        sys.exit('Arena: '+str(exc))
