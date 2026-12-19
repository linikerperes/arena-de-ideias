"""End-to-end tests for the V4 diversity gate; all identities are fixtures."""
import json
import unittest
from collections import Counter
from test_arena import a, batch, fixture


def mapped(pro=False):
    s=fixture('teste',pro,seed=18)
    while s['stage']=='proposta': a.submit(s,batch(s))
    return s


def group(s,keys,code='via'):
    rows=batch(s)
    for label,k in s['labels'].items():
        if k in keys:
            rows[label].update(familia=code)
    return rows


def steel(s):
    assert s['stage']=='steelman'
    rows=batch(s)
    for code,slot in s['labels'].items():
        rows[code].update(s['mapa'][slot])
        rows[code]['auditor']='second-reviewer'
    a.submit(s,rows)


def cycle(s):
    return json.loads(json.dumps(s))


class TestDiversity(unittest.TestCase):
    def test_schools_and_blind_view(self):
        for pro in (True,False):
            s=mapped(pro)
            cards=list(s['cards'].values())
            self.assertEqual(Counter(c[0] for c in cards),dict.fromkeys(a.SCHOOLS,8 if pro else 4))
            self.assertEqual(len(set(c[1] for c in cards)),len(cards))
            self.assertEqual(s['stage'],'mapa')
            jobs=a.brief(s)['trabalhos']
            self.assertTrue(all(set(v)=={'tese','premissa','teste'} for v in jobs.values()))
            self.assertNotIn('fixture-agent',json.dumps(jobs))
            a.submit(s,batch(s))
            self.assertEqual(s['stage'],'critica')
            report=a.summary(s)['diversidade']
            self.assertEqual(report['encaminhadas'],0)
            self.assertEqual(report['inicial'],report['final'])

    def test_invalid_map_does_not_mutate(self):
        s=mapped()
        for update in [dict(auditor='fixture-agent-01'),dict(auditor='local'),
                       dict(viavel=1),dict(forca=True),dict(forca=-1),dict(forca=11),
                       dict(mecanismo='  '),dict(familia='  '),dict(auditor='different-reviewer')]:
            rows=batch(s)
            rows['M01'].update(update)
            snap=cycle(s)
            with self.assertRaises(ValueError): a.submit(s,rows)
            self.assertEqual(s,snap)
        s['ativas']['C02']['tese']=s['ativas']['C01']['tese']
        with self.assertRaisesRegex(ValueError,'idênticas'): a.submit(s,batch(s))

    def test_divergence_round_and_rescue(self):
        for pro in (False,True):
            s=mapped(pro)
            original=a.past(s,'proposta')
            rows=group(s,['C01','C02','C03','C04'])
            inv={v:k for k,v in s['labels'].items()}
            rows[inv['C01']].update(familia='  VIA ',forca=10,viavel=False)
            rows[inv['C02']].update(forca=9)
            a.submit(s,rows)
            steel(s)
            self.assertEqual(a.targets(s),['C01','C03','C04'])
            self.assertEqual(s['diversidade']['inicial']['pares_iguais'],6)
            b=batch(s)
            for k in b: b[k]['tese']='alternativa '+k
            bad=dict(b['C01'],origem=original['C02']['origem'])
            with self.assertRaisesRegex(ValueError,'autor original'): a.submit(s,{'C01':bad})
            self.assertEqual(s['rows'],{})
            a.submit(s,{'C01':b.pop('C01')})
            s=cycle(s)
            self.assertEqual(a.brief(s)['pendentes'],['C03','C04'])
            a.submit(s,b)
            self.assertEqual(s['stage'],'remapa')
            inv={v:k for k,v in s['labels'].items()}
            with self.assertRaisesRegex(ValueError,'taxonomia'): a.submit(s,batch(s))
            r=group(s,['C02','C03'])
            r[inv['C04']]['viavel']=False
            a.submit(s,r)
            self.assertEqual(s['substituidas'],['C01'])
            self.assertEqual(s['diversidade']['aceitas'],1)
            self.assertEqual(s['diversidade']['final']['pares_iguais'],3)
            self.assertEqual(s['ativas']['C01']['tese'],'alternativa C01')
            self.assertEqual(s['ativas']['C03'],a.public_text(original['C03']))
            self.assertEqual(s['ativas']['C04'],a.public_text(original['C04']))
            self.assertEqual(a.brief(s)['trabalhos'][s['pairs']['C01']],s['ativas']['C01']['tese'])
            for _ in range(90):
                if s['stage']=='sintese':break
                a.submit(s,batch(s))
            self.assertEqual(a.brief(s)['originais_resgataveis'],[dict(proposta='C01',**a.public_text(original['C01']))])
            self.assertEqual(a.summary(s)['recebidas'],48 if pro else 24)

    def test_single_family_no_fake_diversity(self):
        s=mapped()
        a.submit(s,group(s,s['alive']))
        steel(s)
        self.assertEqual(len(s['repetidas']),23)
        rows=batch(s)
        for k in rows: rows[k].update(a.public_text(a.past(s,'proposta')[k]))
        a.submit(s,rows)
        a.submit(s,group(s,s['alive']))
        self.assertEqual(s['stage'],'critica')
        self.assertEqual(s['diversidade']['final']['familias'],1)
        self.assertEqual(s['diversidade']['aceitas'],0)
        self.assertEqual(s['diversidade']['final']['pares_iguais'],276)

    def test_protection_only_competitive_and_viable(self):
        s=mapped()
        a.submit(s,batch(s))
        for k in s['alive']: s['mapa'][k]['familia']='dominante'
        for k in ('C23','C22','C21','C20'): s['mapa'][k]['familia']=k
        s['mapa']['C21']['viavel']=False
        while s['stage']!='notas': a.submit(s,batch(s))
        r=batch(s)
        inv={v:k for k,v in s['labels'].items()}
        r[inv['C22']]['notas']=dict.fromkeys(s['weights'],3)
        r[inv['C23']]['notas']=dict.fromkeys(s['weights'],7.2)
        r[inv['C20']]['gravidade']='fatal'
        a.submit(s,r)
        if s['stage']=='minoritaria':a.submit(s,batch(s))
        cut=a.summary(s)['cortes'][0]
        self.assertIn('C01',s['alive'])
        self.assertIn('C23',cut['protegidas'])
        self.assertIn('C23',s['alive'])
        self.assertNotIn('C20',s['alive'])
        self.assertEqual(len(s['alive']),len(set(s['alive'])))
        self.assertEqual(len(s['alive']),12)
        while len(s['alive'])>3: a.submit(s,batch(s))
        self.assertIn('C23',s['alive'])
        self.assertGreaterEqual(a.summary(s)['cortes'][-1]['familias_ativas'],2)

    def test_reserve_not_used_in_blind_map_or_rewrite(self):
        s=fixture('teste')
        rows=batch(s)
        rows['C02']['reserva']=''
        with self.assertRaises(ValueError): a.submit(s,rows)
        rows['C02']['reserva']='alternativa exclusiva da segunda vaga'
        a.submit(s,rows)
        a.submit(s,batch(s))
        self.assertNotIn('exclusiva',json.dumps(a.brief(s)))
        rows=group(s,['C01','C02'])
        next(rows[c] for c,k in s['labels'].items() if k=='C01')['forca']=9
        a.submit(s,rows)
        steel(s)
        jobs=a.brief(s)['trabalhos']
        self.assertEqual(list(jobs),['C02'])
        self.assertNotIn('exclusiva',json.dumps(jobs))
        a.submit(s,batch(s))
        self.assertNotIn('exclusiva',json.dumps(a.brief(s)))
        with self.assertRaisesRegex(ValueError,'taxonomia'): a.submit(s, batch(s))

    def test_previous_schema_read_only(self):
        s=fixture('antiga')
        s['version']=3
        self.assertEqual(a.summary(s)['coleta'],'legado')
        with self.assertRaises(ValueError): a.brief(s)
        with self.assertRaises(ValueError): a.submit(s,batch(s))
