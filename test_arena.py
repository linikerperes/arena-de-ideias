import sys, unittest, tempfile, subprocess, json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'plugins'/'arena-de-ideias'/'skills'/'arena-de-ideias'))
import arena as a

def comprehension(modo='agente_isolado', resultado='passou'):
    return dict(avaliador='revisor-fixture', modo=modo, tarefa='Retomar a atividade',
                resultado=resultado, evidencia='Observação simulada para teste do motor')

PLAN=dict(explorador='scout',caminhos=['via '+str(i) for i in range(8)])

def fixture(*args,**kwargs):
    return a.new(*args,**kwargs,**PLAN)

def batch(s,full=False):
    p=s['stage']
    rows={}
    slots=a.proposal_slots(s) if p=='proposta' and not full else a.targets(s)
    for i,k in enumerate(slots):
        v={f:f+' '+k for f in a.FIELDS[p].split()}
        if p in a.MAPS:
            v.update(auditor='reviewer-99',familia='via-'+s['labels'][k],viavel=True,forca=8)
        if p=='divergencia':
            v.update(origem=a.past(s,'proposta')[k]['origem'])
        if p=='proposta': v.update(origem='fixture-agent-'+k[1:],isolado=True,via=0)
        if p=='critica':
            v.update(revisor='critic-'+str(s['rnd']),objecao='falha no requisito',
                     teste='verificar o resultado',foco=next(iter(s['weights'])),neutra=True)
        if p in a.REVISIONS+('diferenciar',):
            v.update(autor=a.past(s,'proposta')[k]['origem'],revisao='versão '+p+' '+k)
        if p in a.GUARDS:
            old=s['mapa'][s['labels'][k]]
            v.update(auditor='guardian',familia=old['familia'],mecanismo='causa '+old['familia'],
                     viavel=old['viavel'],preservado=True,alertas=[])
        if p=='minoritaria':
            v.update(revisor='advocate-'+str(s['rnd']),subestimada=False)
        if 'gravidade' in v: v['gravidade']='nenhuma'
        if p in a.SCORED:
            v.update(juiz='judge-'+p+'-'+str(len(s['history'])),notas=dict.fromkeys(s['weights'],8))
        if p=='notas': v['aproveitar']=[]
        if p=='auditoria': v.update(auditor='final-auditor',aprovada=True, compreensao=[comprehension()])
        rows[k]=v
    return rows

class TestArena(unittest.TestCase):
    def test_release(self):
        from datetime import date
        skill=Path(a.__file__).resolve().parent
        plugin=skill.parents[1]
        for path in (plugin/'plugin.json',plugin/'.codex-plugin'/'plugin.json'):
            self.assertEqual(json.loads(path.read_text(encoding='utf-8'))['version'],a.VERSION)
        for path in (skill/'SKILL.md',Path(__file__).resolve().parent/'README.md'):
            text=path.read_text(encoding='utf-8')
            self.assertIn('Arena de Ideias '+a.VERSION,text)
            self.assertIn(date.fromisoformat(a.UPDATED).strftime('%d/%m/%Y'),text)
        version=subprocess.check_output([sys.executable,a.__file__,'--version'],encoding='utf-8')
        self.assertEqual(version.strip(),f'Arena de Ideias {a.VERSION} | {a.UPDATED}')
        status=a.summary(fixture('teste'))
        self.assertEqual((status['versao'],status['atualizacao']),(a.VERSION,a.UPDATED))

    def test_distinct_agents_in_batches(self):
        for pro,n in ((False,24),(True,48)):
            for width in (1,4,7,n):
                with self.subTest(pro=pro,width=width):
                    s=fixture('teste',pro,7)
                    proposals=batch(s,full=True)
                    accepted=[]
                    while len(accepted)<n:
                        info=a.summary(s)
                        self.assertEqual((s['stage'],info['coleta']),('proposta','parcial'))
                        self.assertIsNone(info['vencedor'])
                        self.assertEqual(info['agentes_distintos_declarados'],len(accepted))
                        b=a.brief(s,width)
                        self.assertIn('isolado',b['campos'])
                        self.assertEqual(b['faltam'],n-len(accepted))
                        self.assertEqual(b['lote'],len(s['lotes'])+1)
                        ids=b['pendentes']
                        self.assertEqual(ids,list(b['trabalhos']))
                        self.assertEqual(len(ids),min(width,(n//4 if len(accepted)<n//4 else n)-len(accepted)))
                        self.assertEqual(b,a.brief(s,width))  # No reservation on read.
                        a.submit(s,{k:proposals[k] for k in ids})
                        accepted.extend(ids)
                        s=json.loads(json.dumps(s))
                    self.assertEqual(accepted,list(proposals))
                    self.assertEqual(s['stage'],'mapa')
                    status=a.summary(s)
                    self.assertEqual(status['coleta'],'completa')
                    self.assertEqual(status['agentes_distintos_declarados'],n)
                    self.assertEqual(status['faltam'],0)
                    self.assertEqual(status['lotes'],[min(width,m-i) for m in (n//4,3*n//4) for i in range(0,m,width)])
                    self.assertNotIn('fixture-agent',json.dumps(a.brief(s)))
                    with self.assertRaises(ValueError): a.brief(s,width)

    def test_four_agents_cannot_fill_the_draw(self):
        for pro in (False,True):
            s=fixture('teste',pro,7)
            rows=batch(s,full=True)
            for i,row in enumerate(rows.values()):
                row['origem']='agent-%d'%(i%4)
            before=json.dumps(s)
            with self.assertRaisesRegex(ValueError,'agente repetido'): a.submit(s,rows)
            self.assertEqual(json.dumps(s),before)
            a.submit(s,dict(list(rows.items())[:4]))
            before=json.dumps(s)
            with self.assertRaisesRegex(ValueError,'agente repetido'):
                a.submit(s,dict(list(rows.items())[4:8]))
            self.assertEqual(json.dumps(s),before)
            self.assertEqual(a.summary(s)['faltam'],44 if pro else 20)

    def test_agent_identity_after_partial_submission(self):
        s=fixture('teste')
        rows=batch(s)
        a.submit(s,{'C01':rows['C01']})
        for alias in ('fixture-agent-01',' FIXTURE-AGENT-01 ','ｆixture-agent-01'):
            with self.assertRaisesRegex(ValueError,'agente repetido'):
                a.submit(s,{'C02':rows['C02'],'C03':dict(rows['C03'],origem=alias)})
            self.assertEqual(s['lotes'],[['C01']])
            self.assertEqual(list(s['rows']),['C01'])
        a.submit(s,{'C02':rows['C02'],'C03':rows['C03']})
        self.assertEqual(a.summary(s)['lotes'],[1,2])

    def test_requires_real_origin_and_declared_isolation(self):
        s=fixture('teste')
        row=batch(s)['C01']
        for origin in ('local','Local-1','simulado','simulação-23','C01','p12','/root',
                       '<id>','persona local','',None,'a\u200bb'):
            with self.subTest(origin=origin), self.assertRaises(ValueError):
                a.submit(s,{'C01':dict(row,origem=origin)})
        for isolated in (False,1,'true',None):
            with self.assertRaisesRegex(ValueError,'isolado'):
                a.submit(s,{'C01':dict(row,isolado=isolated)})
        del row['isolado']
        with self.assertRaisesRegex(ValueError,'isolado'):
            a.submit(s,{'C01':row})
        self.assertEqual(s['rows'],{})
        self.assertEqual(s['lotes'],[])
        for invalid in (True,0,-1,0.5):
            with self.assertRaises(ValueError): a.brief(s,invalid)

    def test_legacy_is_read_only(self):
        s=fixture('antiga')
        del s['lotes']
        s['rows']['C01']=dict(origem='local',tese='t',premissa='p',teste='x')
        self.assertEqual(a.summary(s)['coleta'],'legado')
        self.assertIsNone(a.summary(s)['agentes_distintos_declarados'])
        with self.assertRaisesRegex(ValueError,'base anterior'): a.brief(s)
        with self.assertRaisesRegex(ValueError,'base anterior'): a.submit(s,{'C02':batch(s)['C02']})

    def test_normal(self): self.run_mode(False)
    def test_pro(self): self.run_mode(True)
    def run_mode(self,pro):
        s=fixture('teste',pro,7,'original')
        self.assertEqual(s['cards'],fixture('teste',pro,7)['cards'])
        self.assertEqual(len(set(tuple(v[1:]) for v in s['cards'].values())),48 if pro else 24)
        sizes=[]
        for _ in range(80):
            b=a.brief(s)
            if s['stage']=='fim': break
            if s['stage']=='critica':
                self.assertEqual(set(s['pairs'].values()),set(s['alive']))
                self.assertTrue(all(k!=v for k,v in s['pairs'].items()))
            if s['stage']=='notas':
                sizes.append(len(s['alive']))
                self.assertNotIn('labels',b)
            a.submit(s,batch(s))
            s=json.loads(json.dumps(s))
        self.assertEqual(sizes,([48] if pro else [])+[24,12,6,3])
        self.assertEqual(s['winner'],'original')
        self.assertEqual(b['resultado'],'original')
        self.assertTrue(a.summary(s)['cortes'][0]['repescagem'])
    def test_invalid(self):
        s=fixture('teste')
        with self.assertRaises(ValueError): a.submit(s,{'C01':{}})
        with self.assertRaises(ValueError): fixture('teste',weights={'x':3})
        with self.assertRaises(ValueError): a.grade(s,{'notas':dict.fromkeys(s['weights'],11)})
        with self.assertRaises(ValueError): json.loads('{"x":1,"x":2}',object_pairs_hook=a.unique)
        self.assertEqual(a.grade(s,{'notas':dict.fromkeys(s['weights'],9),'gravidade':'grave'}),7.5)
    def test_fatal(self):
        s=fixture('teste')
        while s['stage']!='notas': a.submit(s,batch(s))
        rows=batch(s)
        for r in rows.values(): r['gravidade']='fatal'
        a.submit(s,rows)
        if s['stage']=='minoritaria': a.submit(s,batch(s))
        self.assertEqual(s['stage'],'bloqueada')
    def test_audit(self):
        s=fixture('teste')
        while s['stage']!='auditoria': a.submit(s,batch(s))
        rows=batch(s)
        rows['final']['aprovada']=False
        a.submit(s,rows)
        self.assertEqual(s['stage'],'correcao')
        a.submit(s,batch(s))
        a.submit(s,batch(s))
        self.assertEqual(s['stage'],'fim')

    def test_resgates_across_cuts(self):
        for pro in (False,True):
            with self.subTest(pro=pro):
                s=fixture('teste',pro,7)
                expected={}
                while s['stage']!='sintese':
                    rows=batch(s)
                    assignments={}
                    if s['stage']=='notas':
                        self.assertIn('aproveitar',a.brief(s)['campos'])
                        self.assertNotIn('resgates',a.brief(s))
                        rnd=s['rnd']+1
                        assignments=dict(s['labels'])
                        # Eliminate a proposal as fatal during the final cut as well.
                        if len(s['alive'])==3:
                            rows[next(iter(assignments))]['gravidade']='fatal'
                        for label,proposal in assignments.items():
                            rows[label]['aproveitar']=['teste '+proposal] if proposal!='C24' else []
                    a.submit(s,rows)
                    if s['stage']=='minoritaria':
                        a.submit(s,batch(s))
                    for label,proposal in assignments.items():
                        if proposal not in s['alive'] and rows[label]['aproveitar']:
                            expected[proposal]=(rnd,rows[label]['aproveitar'][0])
                    s=json.loads(json.dumps(s))
                brief=a.brief(s)
                self.assertEqual({r['proposta']:(r['rodada'],r['contribuicao']) for r in brief['resgates']},expected)
                self.assertEqual(len(brief['resgates']),len(expected))
                self.assertIn(s['rnd']+1,{r['rodada'] for r in brief['resgates']})
                self.assertTrue(set(expected).isdisjoint(s['alive']))
                self.assertEqual(len(brief['trabalhos']['final']),len(s['alive']))
                self.assertTrue(all('resgates' not in c for c in a.summary(s)['cortes']))
                a.submit(s,batch(s))
                self.assertNotIn('resgates',a.brief(s))

    def test_resgates_validation(self):
        s=fixture('teste',seed=7)
        while s['stage']!='notas': a.submit(s,batch(s))
        rows=batch(s)
        first=next(iter(rows.values()))
        for invalid in (None,[''],['x'*401],['a','b','c'],'texto'):
            with self.subTest(invalid=invalid):
                first['aproveitar']=invalid
                with self.assertRaisesRegex(ValueError,'aproveitar'): a.submit(s,rows)
                self.assertEqual(s['rows'],{})
        first['aproveitar']=['salvar contribuição']
        a.submit(s,rows)
        if s['stage']=='minoritaria': a.submit(s,batch(s))
        self.assertEqual(s['stage'],'critica')

    def test_comprehension_blocks_until_retested(self):
        s=fixture('teste',seed=7,baseline='original')
        while s['stage']!='auditoria': a.submit(s,batch(s))
        self.assertIn('compreensao',a.brief(s)['campos'])
        rows=batch(s)
        for invalid in (None,[],[dict(comprehension(),evidencia='')],[comprehension('local')]):
            with self.subTest(invalid=invalid):
                rows['final']['compreensao']=invalid
                with self.assertRaises(ValueError): a.submit(s,rows)
                self.assertEqual(s['stage'],'auditoria')
                self.assertEqual(s['rows'],{})
        rows['final']['compreensao']=[comprehension(),comprehension(resultado='falhou')]
        a.submit(s,rows)  # Technical approval does not override a comprehension failure.
        self.assertEqual(s['stage'],'correcao')
        self.assertEqual(a.brief(s)['trabalhos']['final'][1]['compreensao'][-1]['resultado'],'falhou')
        a.submit(s,{'final':dict(texto='material corrigido',verificacao='fixture')})
        self.assertEqual(a.brief(s)['trabalhos']['final'],'material corrigido')
        rows=batch(s)
        rows['final']['compreensao']=[comprehension('local','inconclusivo')]
        a.submit(s,rows)
        self.assertEqual(s['stage'],'auditoria')
        self.assertNotIn('resultado',a.brief(s))
        a.submit(s,batch(s))
        self.assertEqual(s['stage'],'fim')
        self.assertIn('comparar',[h['stage'] for h in s['history']])
        self.assertEqual(a.brief(s)['resultado'],'material corrigido')
        self.assertNotIn('compreensao',a.brief(s)['campos'])

    def test_cli_resgate_and_comprehension(self):
        with tempfile.TemporaryDirectory() as d:
            db=str(Path(d)/'arena.db')
            def cli(*args,data=None,rc=0):
                run=subprocess.run([sys.executable,a.__file__,db,*args],
                                   input=json.dumps(data,ensure_ascii=False),
                                   capture_output=True,text=True,encoding='utf-8')
                self.assertEqual(run.returncode,rc,run.stderr)
                return json.loads(run.stdout) if rc==0 else run.stderr
            cli('init','--seed','7',data={**PLAN,'task':'Retomar a atividade'})
            state=cli('export')
            while state['stage']!='sintese':
                rows=batch(state)
                if state['stage']=='notas' and state['rnd']==0:
                    for row in rows.values(): row['aproveitar']=['Verificar retomada após interrupção']
                cli('submit','--stage',cli('next')['token'],data=rows)
                state=cli('export')
            synth=cli('next')
            self.assertEqual(len(synth['resgates']),12)
            self.assertTrue(all(r['contribuicao']=='Verificar retomada após interrupção' for r in synth['resgates']))
            cli('submit','--stage',synth['token'],data=batch(state))
            duel=cli('export')
            self.assertEqual(duel['stage'],'duelo')
            cli('submit','--stage',cli('next')['token'],data=batch(duel))
            audit=cli('export')
            token=cli('next')['token']
            rows=batch(audit)
            del rows['final']['compreensao']
            self.assertIn('informe compreensao',cli('submit','--stage',token,data=rows,rc=1))
            self.assertEqual(cli('next')['token'],token)
            self.assertEqual(cli('submit','--stage',token,data=batch(audit))['etapa'],'fim')

    def test_restart(self):
        with tempfile.TemporaryDirectory() as d:
            def cli(*args,data={},ok=True):
                r=subprocess.run([sys.executable,'-B',a.__file__,d+'/test.db',*args],input=json.dumps(data,ensure_ascii=False),encoding='utf-8',capture_output=True)
                self.assertEqual(r.returncode==0,ok,r.stderr)
                if ok:return json.loads(r.stdout)
            cli('init',data={**PLAN,'task':'Ação e revisão 🏆'})
            row={'C01':batch(fixture('teste'))['C01']}
            cli('submit','--stage','0-proposta',data=row)
            cli('submit','--stage','0-proposta',data=row,ok=False)
            cli('submit','--stage','4-notas',data=row,ok=False)
            self.assertEqual(cli('next')['faltam'],23)
            b=cli('next','--lote','4')
            self.assertEqual(b['pendentes'],['C02','C03','C04','C05'])
            cli('next','--lote','0',ok=False)
            cli('submit','--stage',b['token'],data={'C02':row['C01']},ok=False)
            self.assertEqual(cli('next','--lote','4'),b)
            rows=batch(fixture('teste'))
            cli('submit','--stage',b['token'],data={k:rows[k] for k in b['pendentes']})
            self.assertEqual(cli('status')['lotes'],[1,4])
            self.assertEqual(cli('status')['faltam'],19)
            self.assertEqual(cli('export')['lotes'],[['C01'],b['pendentes']])
            cli('init',data={**PLAN,'task':'outro'},ok=False)
            self.assertEqual(cli('export')['task'],'Ação e revisão 🏆')
if __name__=='__main__':unittest.main()
