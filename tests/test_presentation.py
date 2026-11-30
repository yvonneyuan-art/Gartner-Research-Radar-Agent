import copy
import tempfile
import unittest
from pathlib import Path
from radar.runner import load, save, render, decorate, ROOT
from radar.presentation import group_insights, library_groups, notebook, prose


class PresentationTests(unittest.TestCase):
    def test_cleanup_preserves_numbers_links_and_escaping(self):
        self.assertEqual(prose('本周AI支出2026年增49.5%[citation:abc123]。'),
                         '本周 AI 支出 2026 年增 49.5%。')
        self.assertEqual(prose('https://example.com/AI2026'), 'https://example.com/AI2026')
        self.assertEqual(prose('治理【b870fbd16e94e034】，参考[062]与[df1509bef81a7c73]。'),
                         '治理，参考[062]与。')

    def test_cross_topic_card_has_one_primary_home_and_a_secondary_link(self):
        kubevirt = {'topics': ['Virtualization', 'Kubernetes'], 'reading': {'tier': 'priority'}}
        governance = {'topics': ['Agentic AI', 'AI Security'], 'library_direction': 'AI Security',
                      'reading': {'tier': 'reference'}}
        groups = {g['label']: g for g in library_groups([kubevirt, governance])}
        self.assertEqual(sum(g['count'] for g in groups.values()), 2)
        self.assertEqual(groups['虚拟化']['tiers']['priority'], [kubevirt])
        self.assertEqual(groups['容器与 Kubernetes']['related'], [kubevirt])
        self.assertEqual(groups['AI 安全与治理']['tiers']['reference'], [governance])
        self.assertEqual(groups['智能体 AI']['related'], [governance])

    def test_team_view_keeps_findings_and_backreads_in_their_own_timeline(self):
        old = load(ROOT / 'bootstrap/2026-09-18.json', {})
        new = copy.deepcopy(old)
        topic = 'Virtualization'
        record = next(r for r in old['records'] if topic in r['topics'])
        point = {'text': '虚拟化迁移验证', 'sources': [record['id']]}
        old['analysis']['themes'] = {topic: [point]}
        new['end'] = '2026-09-25'
        new['records'] = [dict(record, status='补充背景', reading={'tier': 'priority'})]
        new['analysis']['themes'] = {}
        new['analysis']['backreads'] = [dict(point, topic=topic)]
        model = notebook([decorate(old), decorate(new)])
        sections = {s['label']: s for s in model['topic_sections']}
        vm = sections['虚拟化']
        self.assertEqual(vm['anchor'], 'theme-virtualization')
        self.assertEqual(vm['library'], 'library-virtualization')
        self.assertEqual(vm['current']['points'], [])
        self.assertEqual(vm['current']['picks'][0]['sources'], point['sources'])
        self.assertEqual(vm['history'][0]['points'], [point])
        self.assertIsNone(sections['云管理与 FinOps']['current'])
        self.assertFalse(sections['云管理与 FinOps']['history'])

    def test_insight_topics_follow_the_finding_and_support_legacy_aliases(self):
        records = [dict(anchor='old', topics=['Virtualization', 'AI Security'])]
        items = [dict(text='部署要求', topics=['HCI', 'Virtualization'], sources=['new']),
                 dict(text='旧版判断', sources=['new'])]
        blocks = [dict(points=items)]
        group_insights(blocks, records, {'new': 'old'}, ['Virtualization', 'HCI', 'AI Security'])
        self.assertEqual([g['slugs'] for g in blocks[0]['groups']],
                         [['virtualization', 'hci'], ['virtualization']])
        self.assertEqual([g['points'] for g in blocks[0]['groups']], [[items[0]], [items[1]]])

    def test_modules_merge_updates_and_preserve_source_links(self):
        old = load(ROOT / 'bootstrap/2026-09-18.json', {})
        new = copy.deepcopy(old)
        new['end'] = '2026-09-25'
        new['initial'] = False
        new['records'] = [copy.deepcopy(old['records'][0])]
        new['records'][0]['id'] = 'alternate-id'
        new['records'][0]['summary'] = '新增AI摘要2026年[citation:internal]。'
        new['records'][0]['status'] = '本周更新'
        new['analysis']['core'] = [{'text': '本周AI变化[citation:internal]', 'sources': ['alternate-id']}]
        result = notebook([decorate(old), decorate(new)])
        self.assertEqual(len(result['records']), len(old['records']))
        self.assertEqual(result['aliases']['alternate-id'], old['records'][0]['id'])
        self.assertFalse(any(r['is_new'] for r in result['records']))
        self.assertEqual([r['number'] for r in reversed(result['records'])],
                         [f'{n:03d}' for n in range(1, len(result['records']) + 1)])
        expected = result['numbers'][result['aliases']['alternate-id']]
        with tempfile.TemporaryDirectory() as directory:
            data = Path(directory)
            save(data / 'reports/2026-09-18.json', old)
            render(new, data / 'site')
            html = (data / 'site/index.html').read_text()
            self.assertNotIn('[citation:', html)
            self.assertNotIn('[依据', html)
            self.assertIn('>[%s]</a>' % expected, html)
            self.assertNotIn('<table', html)
            self.assertEqual(html.count('<h2>研究汇总</h2>'), 1)
            self.assertEqual(html.count('<article '), len(old['records']))
            self.assertIn('新增 AI 摘要 2026 年', html)
            self.assertIn('href="#r-' + old['records'][0]['id'] + '"', html)
            self.assertNotIn('研究类型：', html)
            self.assertNotIn('本期新增', html)
