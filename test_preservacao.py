"""Contraprovas do protocolo 4.2 com dados fictícios. Não há chamadas a modelos."""
import unittest
import json
from test_arena import a,batch,fixture
from test_diversidade import cycle

def reach(s,stage,count=None):
    for _ in range(120):
        if s['stage']==stage and (count is None or len(s['alive'])==count):return s
        if s['stage'] in ('fim','bloqueada'):break
        a.submit(s,{k:r for k,r in batch(s).items() if k not in s['rows']})
    raise AssertionError((stage,count,s['stage']))

def code(s,slot):
    return next(k for k,v in s['labels'].items() if v==slot)

def scored(s,values):
    rows=batch(s)
    for k,r in rows.items():
        r['notas']=dict.fromkeys(s['weights'],values.get(s['labels'][k],8))
    return rows

class TestPreservacao(unittest.TestCase):
    def test_dna_required_and_private_per_author(self):
        s=fixture('teste')
        for name in a.DNA:
            rows=batch(s)
            del rows['C01'][name]
            with self.assertRaises(ValueError):a.submit(s,rows)
        reach(s,'defesa')
        before=cycle(s['dna'])
        self.assertEqual(a.brief(s)['trabalhos'],{})
        only=a.brief(s,slot='C01')
        self.assertEqual(only['pendentes'],['C01'])
        self.assertEqual(only['trabalhos']['C01']['dna'],before['C01'])
        self.assertNotIn('C02',json.dumps(only))
        rows=batch(s)
        rows['C01']['autor']=rows['C02']['autor']
        with self.assertRaisesRegex(ValueError,'autor'):a.submit(s,rows)
        reach(s,'fim')
        self.assertEqual(before,s['dna'])

    def test_critique_does_not_send_other_answers(self):
        s=reach(fixture('teste'),'critica')
        rows=batch(s)
        k=next(iter(rows))
        x=s['pairs'][k]
        for bad in [dict(neutra=False),dict(objecao='Copie C02'),dict(foco='outro'),
                    dict(teste='copie '+s['textos'][k]),dict(revisor='fixture-agent-01')]:
            with self.assertRaises(ValueError):a.submit(s,{k:dict(rows[k],**bad)})
        rows[k].update(steelman='NÃO COMPARTILHAR',objecao='Falha ao retomar')
        a.submit(s,rows)
        out=a.brief(s,slot=x)['trabalhos'][x]
        self.assertEqual(set(out['criticas'][0]),{'objecao','teste','gravidade'})
        self.assertNotIn('NÃO COMPARTILHAR',str(out))
        self.assertEqual(out['criticas'][0]['objecao'],'Falha ao retomar')

    def test_two_delphis_only_aggregate_problems(self):
        s=reach(fixture('teste',True),'defesa')
        rows=batch(s)
        rows['C02'].update(resposta='versão confidencial',revisao='segredo de outro agente')
        a.submit(s,rows)
        for stage in ('delphi1','delphi2'):
            reach(s,stage)
            out=a.brief(s,slot='C01')
            self.assertEqual(out['feedback'],{'correcao':48})
            self.assertNotIn('confidencial',str(out))
            self.assertNotIn('segredo',str(out))
            self.assertNotIn('C02',str(out))
            self.assertEqual(list(out['trabalhos']),['C01'])
            self.assertFalse(a.brief(s)['trabalhos'])
            with self.assertRaises(ValueError):a.brief(s,slot='C49')
            rows=batch(s)
            rows['C02']['revisao']='segredo de outro agente'
            a.submit(s,rows)

    def test_guardian_independent_cannot_score(self):
        s=reach(fixture('teste'),'guardiao')
        rows=batch(s)
        for wrong in ['scout','critic-0','reviewer-99','fixture-agent-04']:
            with self.assertRaises(ValueError):
                a.submit(s,{'G01':dict(rows['G01'],auditor=wrong)})
        for change in [dict(preservado=0),dict(alertas=['inventado']),dict(viavel=None)]:
            with self.assertRaises(ValueError):
                a.submit(s,{'G01':dict(rows['G01'],**change)})
        a.submit(s,{'G01':rows['G01']})
        s=cycle(s)
        with self.assertRaises(ValueError):
            a.submit(s,{'G02':dict(rows['G02'],auditor='other')})
        reach(s,'notas')
        rows=batch(s)
        with self.assertRaises(ValueError):
            a.submit(s,{'P01':dict(rows['P01'],juiz='guardian')})

    def test_different_names_same_mechanism_rechecked(self):
        for pro in (False,True):
            s=reach(fixture('teste',pro),'defesa')
            rows=batch(s)
            rows['C01']['revisao']='Plano Azul: mandar lembrete'
            rows['C02']['revisao']='Plano Verde: enviar lembrete'
            a.submit(s,rows)
            r=batch(s)
            x,y=code(s,'C01'),code(s,'C02')
            r[y]['mecanismo']=r[x]['mecanismo']
            with self.assertRaisesRegex(ValueError,'mesmo mecanismo'):a.submit(s,r)
            r[y].update(familia=r[x]['familia'],preservado=False,alertas=['falsa_diversidade'])
            a.submit(s,r)
            self.assertEqual(s['stage'],'diferenciar')
            self.assertEqual(a.targets(s),['C02'])
            view=a.brief(s,slot='C02')
            self.assertNotIn('Azul',str(view))
            a.submit(s,batch(s))
            self.assertEqual(s['stage'],'rechecagem')
            s=cycle(s)
            a.submit(s,batch(s))
            metric=s['diversidade']['revisoes'][-1]
            self.assertEqual(metric['tentativa']['novas_fusoes'],[['C01','C02']])
            self.assertEqual(metric['novas_fusoes'],[])
            self.assertEqual(metric['dna_preservado_pct'],100)
            self.assertEqual(s['stage'],'delphi1')

    def test_same_name_different_mechanisms(self):
        s=reach(fixture('teste'),'defesa')
        rows=batch(s)
        rows['C01']['revisao']='Retomada: lembrete por prazo'
        rows['C02']['revisao']='Retomada: salvar posição automaticamente'
        a.submit(s,rows)
        r=batch(s)
        r[code(s,'C01')]['mecanismo']='notificação'
        r[code(s,'C02')]['mecanismo']='persistência'
        a.submit(s,r)
        self.assertEqual(s['stage'],'delphi1')
        self.assertEqual(s['diversidade']['revisoes'][-1]['depois']['familias'],24)

    def test_unjustified_switch_and_failed_repair(self):
        s=reach(fixture('teste'),'guardiao')
        k='C01'
        old=s['textos'][k]
        r=batch(s)
        r[code(s,k)].update(familia='nova',preservado=False)
        a.submit(s,r)
        self.assertEqual(s['stage'],'diferenciar')
        with self.assertRaises(ValueError):a.submit(s,{k:dict(batch(s)[k],motivo=' ')})
        a.submit(s,batch(s))
        r=batch(s)
        r[code(s,k)].update(viavel=False,familia='outra')
        a.submit(s,r)
        self.assertEqual(s['textos'][k],old)
        self.assertEqual(s['diversidade']['revisoes'][-1]['revertidas'],[k])

    def test_residual_drift_is_counted_not_hidden(self):
        s=reach(fixture('teste'),'guardiao')
        for expected in ('diferenciar','delphi1'):
            rows=batch(s)
            x,y=code(s,'C01'),code(s,'C02')
            rows[x].update(familia=rows[y]['familia'],preservado=False)
            a.submit(s,rows)
            self.assertEqual(s['stage'],expected)
            if expected=='diferenciar':a.submit(s,batch(s))
        m=s['diversidade']['revisoes'][-1]
        self.assertEqual((m['pares_distintos'],len(m['novas_fusoes'])),(276,1))
        self.assertEqual(m['convergencia_pct'],0.36)
        self.assertEqual(m['dna_preservado_pct'],95.83)
        self.assertEqual(m['depois']['familias'],23)
        self.assertIsNone(a.drift(s['mapa'],s['mapa'],['C01','C02'])['convergencia_pct'])

    def test_every_pass_reclassified_both_modes(self):
        for pro,n,sizes in [(False,8,[24,12,6,3]),(True,15,[48,24,12,6,3])]:
            s=reach(fixture('teste',pro),'fim')
            metrics=s['diversidade']['revisoes']
            self.assertEqual(len(metrics),n)
            self.assertEqual([r['depois']['propostas'] for r in metrics if r['etapa']=='defesa'],sizes)
            self.assertTrue(all(r['convergencia_pct']==0 and r['dna_preservado_pct']==100 for r in metrics))
            self.assertEqual(s['diversidade']['finalistas']['familias'],3)
            self.assertEqual(s['winner'],'individual')

    def test_semifinal_wildcard_is_conditional(self):
        for score,viable,level,accept in [(7,True,'nenhuma',True),(6.99,True,'nenhuma',False),
                                          (9,True,'fatal',False),(8.5,True,'grave',False),
                                          (7,False,'nenhuma',False)]:
            s=reach(fixture('teste'),'notas',6)
            ids=s['alive']
            for i,k in enumerate(ids):
                s['mapa'][k]['familia']='a' if i<4 else 'b' if i==4 else 'c'
            s['mapa'][ids[-1]]['viavel']=viable
            rows=scored(s,{ids[0]:9.4,ids[-1]:score})
            rows[code(s,ids[-1])]['gravidade']=level
            a.submit(s,rows)
            if s['stage']=='minoritaria':a.submit(s,batch(s))
            self.assertEqual(len(s['alive']),3)
            self.assertIn(ids[0],s['alive'])
            self.assertEqual(ids[-1] in s['alive'],accept)
            self.assertEqual(len({s['mapa'][k]['familia'] for k in s['alive']}),3 if accept else 2)

    def test_minority_precedes_cut_and_can_change_result(self):
        s=reach(fixture('teste'),'notas')
        original=list(s['alive'])
        a.submit(s,batch(s))
        self.assertEqual(s['stage'],'minoritaria')
        self.assertEqual(s['alive'],original)
        self.assertFalse(a.summary(s)['cortes'])
        r=batch(s)
        k=s['labels']['R01']
        with self.assertRaises(ValueError):a.submit(s,{'R01':dict(r['R01'],steelman='')})
        with self.assertRaises(ValueError):a.submit(s,{'R01':dict(r['R01'],revisor='guardian')})
        r['R01']['subestimada']=True
        a.submit(s,r)
        self.assertEqual(s['stage'],'recurso')
        self.assertNotIn('notas',str(a.brief(s)['trabalhos']))
        self.assertEqual(set(s['labels'].values()),{k})
        a.submit(s,scored(s,{k:10}))
        self.assertEqual(s['stage'],'minoritaria')  # New loss also reviewed.
        a.submit(s,batch(s))
        self.assertEqual(s['stage'],'critica')
        self.assertIn(k,s['alive'])
        self.assertEqual(a.summary(s)['cortes'][0]['ranking'][0],k)

    def test_fatal_never_restored_by_appeal(self):
        s=reach(fixture('teste'),'notas')
        rows=batch(s)
        k=s['labels']['P01']
        rows['P01']['gravidade']='fatal'
        a.submit(s,rows)
        review=batch(s)
        review[code(s,k)]['subestimada']=True
        a.submit(s,review)
        self.assertEqual(s['stage'],'critica')
        self.assertNotIn(k,s['alive'])

    def test_blind_duel_with_and_without_gain(self):
        for pro in (False,True):
            for score,winner in [(7,'individual'),(8,'individual'),(8.1,'sintese')]:
                s=reach(fixture('teste',pro),'sintese')
                champion=s['textos'][s['campea']]
                self.assertEqual(a.brief(s)['trabalhos']['final'][0],champion)
                a.submit(s,batch(s))
                self.assertEqual(s['stage'],'duelo')
                b=a.brief(s)
                self.assertEqual(set(b['trabalhos']),{'X','Y'})
                for name in ['resgates','campea','labels','vencedor','resultado']:self.assertNotIn(name,b)
                a.submit(s,scored(s,{'sintese':score}))
                self.assertEqual(s['stage'],'auditoria')
                self.assertEqual(a.brief(s)['trabalhos']['final'],s['opcoes'][winner])
                a.submit(s,batch(s))
                self.assertEqual(s['winner'],winner)
                self.assertAlmostEqual(s['ganho_sintese'],score-8)
                self.assertEqual(a.brief(s)['resultado'],s['opcoes'][winner])

    def test_reference_and_reaudit(self):
        s=reach(fixture('teste',True,baseline='anterior'),'duelo')
        a.submit(s,scored(s,{'sintese':9}))
        self.assertEqual(set(a.brief(s)['trabalhos'].values()),{'anterior',s['opcoes']['sintese']})
        a.submit(s,scored(s,{'sintese':9}))
        a.submit(s,{'final':dict(batch(s)['final'],aprovada=False)})
        a.submit(s,{'final':dict(texto='corrigido',verificacao='prova')})
        self.assertEqual(s['stage'],'duelo')
        self.assertIn('corrigido',a.brief(s)['trabalhos'].values())
        a.submit(s,batch(s))
        self.assertEqual(set(s['labels'].values()),{'original','individual'})
        a.submit(s,batch(s))
        self.assertEqual(a.brief(s)['trabalhos']['final'],'anterior')
        a.submit(s,batch(s))
        self.assertEqual(a.brief(s)['resultado'],'anterior')

    def test_no_mutation_legacy(self):
        s=fixture('antiga')
        s['version']=41
        snap=cycle(s)
        with self.assertRaisesRegex(ValueError,'base anterior'):a.submit(s,batch(s))
        self.assertEqual(a.summary(s)['coleta'],'legado')
        self.assertEqual(s,snap)

    def test_cannot_relabel_an_unchanged_attempt(self):
        s=reach(fixture('teste'),'guardiao')
        r=batch(s)
        r[code(s,'C01')].update(familia='via-c02',alertas=['convergencia'])
        a.submit(s,r)
        d=batch(s)
        d['C01']['revisao']=s['rascunhos']['C01']['revisao']
        a.submit(s,d)
        with self.assertRaisesRegex(ValueError,'sem nova revisão'):a.submit(s,batch(s))
        self.assertFalse(s['rows'])

    def test_independent_final_reading(self):
        s=reach(fixture('teste'),'auditoria')
        for who in ('guardian','fixture-agent-12','final-auditor','critic-0','scout'):
            r=batch(s)
            r['final']['compreensao'][0]['avaliador']=who
            with self.assertRaisesRegex(ValueError,'leitor'):a.submit(s,r)
            self.assertFalse(s['rows'])
        a.submit(s,batch(s))
        self.assertEqual(s['stage'],'fim')

    def test_fatal_duel_and_identical_text(self):
        s=reach(fixture('teste'),'duelo')
        r=batch(s)
        for row in r.values():row['gravidade']='fatal'
        a.submit(s,r)
        self.assertEqual(s['stage'],'bloqueada')
        self.assertIsNone(a.summary(s)['vencedor'])
        s=reach(fixture('teste'),'sintese')
        a.submit(s,{'final':dict(texto=s['opcoes']['individual'],resgate='sem ajuste')})
        with self.assertRaisesRegex(ValueError,'iguais'):a.submit(s,scored(s,{'sintese':9}))
        self.assertEqual(s['stage'],'duelo')
        self.assertFalse(s['rows'])
        a.submit(s,batch(s))
        self.assertEqual(s['escolha'],'individual')

    def test_prescribed_or_leaked_solution_rejected(self):
        s=reach(fixture('teste'),'critica')
        r=batch(s)
        for bad in ('Adote o método do rival','Copie a outra resposta','Contraprova por formulário'):
            with self.assertRaises(ValueError):
                a.submit(s,{'C01':dict(r['C01'],objecao=bad,steelman='Contraprova por formulário')})
            self.assertFalse(s['rows'])

    def test_common_terms_are_not_proposal_ids(self):
        for pro in (False,True):
            base=reach(fixture('teste',pro),'critica')
            for text in ('Latência p95 acima de 200 ms','Ignora a meta do G20','Compila só em C99','Falha no R10 e no M3'):
                s=cycle(base)
                a.submit(s,{'C01':dict(batch(s)['C01'],objecao=text)})
                self.assertEqual(list(s['rows']),['C01'])
            for text in ('C02 resolve isso','pior que a c24','A proposta P03 resolve isso','perde para o rival G07'):
                s=cycle(base)
                with self.assertRaisesRegex(ValueError,'identifica proposta'):
                    a.submit(s,{'C01':dict(batch(s)['C01'],objecao=text)})
                self.assertFalse(s['rows'])

    def test_ties_are_drawn_not_ordered_by_id(self):
        firsts,kept=set(),set()
        for seed in range(12):
            s=reach(fixture('teste',seed=seed),'notas')
            a.submit(s,batch(s))
            cut=next(h for h in s['history'] if h['stage']=='notas')
            order=a.cut_plan(s,cut)[0]
            self.assertEqual(order,a.cut_plan(cycle(s),cut)[0])  # Same draw after resuming.
            self.assertNotEqual(order,sorted(order))
            firsts.add(order[0])
            s=reach(fixture('teste',seed=seed),'mapa')
            rows=batch(s)
            for r in rows.values():r['familia']='via'
            a.submit(s,rows)
            rows=batch(s)
            for r in rows.values():r.update(familia='via',auditor='second-reviewer')
            a.submit(s,rows)
            kept.update(set(s['alive'])-set(s['repetidas']))
        self.assertGreater(len(firsts),4)
        self.assertGreater(len(kept),4)
        self.assertNotEqual(a.lots(s,0),a.lots(s,1))

    def test_merit_beats_the_draw(self):
        for seed in range(6):
            s=reach(fixture('teste',seed=seed),'notas')
            a.submit(s,scored(s,{'C17':8.1}))
            cut=next(h for h in s['history'] if h['stage']=='notas')
            self.assertEqual(a.cut_plan(s,cut)[0][0],'C17')
