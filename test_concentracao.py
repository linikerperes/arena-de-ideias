"""Protocol checks. No execution of real agents is claimed by these tests."""
import unittest
from test_arena import a, batch, fixture, PLAN
from test_diversidade import mapped, group, steel, cycle


class ConcentrationTests(unittest.TestCase):
    def test_plan_required_and_unique(self):
        for routes in ([], ['a']*8, ['a',' A ','b','c','d','e'], ['x']*13):
            with self.assertRaises(ValueError):
                a.new('verificar',explorador='scout',caminhos=routes)
        with self.assertRaises(ValueError):
            a.new('verificar',caminhos=PLAN['caminhos'],explorador='local')
        s=fixture('verificar')
        rows=batch(s)
        rows['C01']['origem']='scout'
        with self.assertRaises(ValueError): a.submit(s,rows)

    def test_control_then_aggregate_only(self):
        for pro,n in ((False,6),(True,12)):
            s=fixture('contagem',pro)
            view=a.brief(s,48)
            self.assertEqual(len(view['pendentes']),n)
            self.assertTrue(all(x=={'controle':True} for x in view['trabalhos'].values()))
            with self.assertRaises(ValueError): a.submit(s,batch(s,full=True))
            rows=batch(s)
            rows['C01']['via']=False
            with self.assertRaises(ValueError): a.submit(s,rows)
            rows['C01']['via']=0
            rows['C01']['tese']='privado'
            a.submit(s,rows)
            view=a.brief(cycle(s),3)
            self.assertNotIn('privado',str(view))
            self.assertEqual([r['explorar'] for r in view['trabalhos'].values()],s['caminhos'][1:4])
            self.assertTrue(all(r['evitar']==['via 0'] for r in view['trabalhos'].values()))

    def test_metrics_and_boundaries(self):
        def metric(counts):
            rows=[dict(familia=k,viavel=True) for k,n in enumerate(counts) for _ in range(n)]
            return a.diversity(dict(enumerate(rows)))
        self.assertEqual(metric([6]*4)['faixa'],'saudavel')
        self.assertEqual(metric([4,3,3])['faixa'],'atencao')
        self.assertEqual(metric([10,7,7])['faixa'],'obrigatoria')
        self.assertEqual(metric([14,4,3,1,1,1])['efetiva'],2.571)
        self.assertEqual(metric([1]*48)['efetiva'],48)
        self.assertEqual(metric([24])['efetiva'],1)

    def test_steelman_before_any_replacement(self):
        s=mapped()
        a.submit(s,group(s,['C01','C02']))
        self.assertEqual(s['stage'],'steelman')
        self.assertNotIn('repetidas',s)
        self.assertEqual(len(a.targets(s)),2)
        rows=batch(s)
        for v in rows.values():
            v.update(auditor='second-reviewer')
        code=next(iter(rows))
        for field in ('steelman','evidencia','condicao','diferenca'):
            bad=cycle(rows)
            bad[code][field]=' '
            with self.assertRaises(ValueError): a.submit(s,bad)
        with self.assertRaises(ValueError):a.submit(s,batch(s))
        key=list(rows)[0]
        a.submit(s,{key:rows.pop(key)})
        self.assertEqual(s['stage'],'steelman')
        s=cycle(s)
        a.submit(s,rows)
        self.assertEqual(s['stage'],'critica')
        self.assertEqual(s['diversidade']['apos_steelman']['familias'],24)
        self.assertEqual(s['diversidade']['encaminhadas'],0)

    def test_singleton_cannot_be_displaced_without_steelman(self):
        s=mapped()
        a.submit(s,group(s,['C01','C02']))
        rows=batch(s)
        for row in rows.values():
            row.update(auditor='reviewer-other',familia=s['mapa']['C03']['familia'])
        with self.assertRaisesRegex(ValueError,'sem Steelman'):
            a.submit(s,rows)
        self.assertFalse(s['rows'])
        self.assertEqual(s['stage'],'steelman')
        steel(s)
        self.assertEqual(s['stage'],'divergencia')

    def test_justified_substitute_and_no_reconcentration(self):
        s=mapped()
        rows=group(s,['C01','C02','C03','C04','C05','C06'])
        next(rows[c] for c,k in s['labels'].items() if k=='C01')['forca']=9
        a.submit(s,rows)
        steel(s)
        self.assertEqual(s['repetidas'],['C02','C03','C04','C05','C06'])
        rows=batch(s)
        for k,v in rows.items():
            v.update(tese='revisada '+k,origem='independent',substituto=True)
        with self.assertRaises(ValueError):a.submit(s,rows)
        for v in rows.values():v['impedimento']='agente encerrado'
        a.submit(s,rows)
        m=batch(s)
        for code,slot in s['labels'].items():
            if slot in s['repetidas']:m[code]['familia']='outra'
            elif slot=='C01':m[code]['familia']='via'
            if slot=='C02':m[code]['forca']=2
        a.submit(s,m)
        self.assertEqual(len(s['substituidas']),3)
        self.assertNotIn('C02',s['substituidas'])
        self.assertEqual(s['diversidade']['final']['maior'],3)
        self.assertEqual(a.summary(s)['agentes_distintos_declarados'],24)
        while s['stage']!='sintese':a.submit(s,batch(s))
        self.assertEqual(len(a.brief(s)['steelmans_pre_corte']),6)
