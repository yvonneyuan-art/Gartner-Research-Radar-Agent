"""Presentation-only cleanup; original research and provenance remain intact."""
import re
from datetime import date
from markupsafe import Markup
from .research import backread_date, canonical

TITLE = 'Gartner 周报：虚拟化、私有云、容器、AI'


DIRECTIONS = {
    'Virtualization': '虚拟化',
    'Cloud / Private & Hybrid': '云（私有云与混合云）',
    'HCI': '超融合（HCI）',
    'Kubernetes': '容器与 Kubernetes',
    'Cloud Management & FinOps': '云管理与 FinOps',
    'AI Infrastructure': 'AI 基础设施',
    'Agentic AI': '智能体 AI',
    'AI Security': 'AI 安全与治理',
}
PRIORITIES = {
    'priority': 'P1 优先阅读',
    'reference': 'P2 专题参考',
    'lead': 'P3 待核实线索',
    'peripheral': 'P4 低相关归档',
}


def direction_slug(direction):
    if direction in DIRECTIONS:
        return re.sub(r'[^a-z0-9]+', '-', direction.lower()).strip('-')
    return 'custom-' + direction.encode().hex()


def library_groups(records):
    """One full entry per source; secondary directions link to its stable anchor."""
    groups = {}
    def group(direction):
        if direction not in groups:
            groups[direction] = {'label': DIRECTIONS.get(direction, direction), 'slug': direction_slug(direction),
                                 'count': 0, 'tiers': {t: [] for t in PRIORITIES}, 'related': []}
        return groups[direction]

    for record in records:  # newest first within each reading tier
        reading = record.get('reading') or {}
        topics = list(dict.fromkeys(record.get('topics') or []))
        primary = record.get('library_direction') or next(iter(topics), '其他研究')
        tier = reading.get('tier')
        tier = tier if tier in PRIORITIES else 'lead'
        main = group(primary)
        main['tiers'][tier].append(record)
        main['count'] += 1
        directions = list(dict.fromkeys([primary, *topics]))
        record['direction_slugs'] = [direction_slug(t) for t in directions]
        record['direction_names'] = [DIRECTIONS.get(t, t) for t in directions]
        record['priority_label'] = PRIORITIES[tier]
        for other in directions[1:]:
            group(other)['related'].append(record)

    return [groups[k] for k in dict.fromkeys([*DIRECTIONS, *groups]) if k in groups]


def group_insights(blocks, records, aliases, enabled):
    """Use editorial topics, with cited primary directions for older untagged editions."""
    primary = {r['anchor']: r.get('library_direction') or next(iter(r.get('topics') or ()), None)
               for r in records}
    for block in blocks:
        groups = {}
        for point in block['points']:
            topics = point.get('topics') or []
            if not isinstance(topics, list):
                topics = []
            chosen = {t for t in topics if isinstance(t, str) and t in enabled}
            if not chosen:
                chosen = {primary.get(aliases.get(ref)) for ref in point.get('sources', [])}
            key = tuple(t for t in enabled if t in chosen)
            groups.setdefault(key, []).append(point)
        block['groups'] = [
            dict(slugs=[direction_slug(t) for t in key], label=' · '.join(DIRECTIONS.get(t, t) for t in key),
                 points=points) for key, points in groups.items()
        ]


def prose(value):
    if isinstance(value, Markup) or not isinstance(value, str) or value.startswith(('https://', 'http://')):
        return value
    value = re.sub(r'\[citation\s*:[^\]]*\]', '', value, flags=re.I)
    value = re.sub(r'(?:【\s*[0-9a-f]{12,64}\s*】|\[\s*[0-9a-f]{12,64}\s*\])', '', value, flags=re.I)
    value = re.sub(r'(?<=[\u3400-\u9fff])(?=[A-Za-z0-9])', ' ', value)
    value = re.sub(r'(?<=[A-Za-z0-9%％])(?=[\u3400-\u9fff])', ' ', value)
    return value


def notebook(editions):
    """Merge documents across editions; append analysis within each module."""
    records, aliases, cores, signals, themes = {}, {}, [], [], {}
    seen = {}
    latest = editions[-1]['end']

    def points(items, module):
        result = []
        for point in items:
            text = prose(point['text']).strip()
            key = (text, tuple(sorted(point.get('sources', []))))
            if key not in seen.setdefault(module, set()):
                seen[module].add(key)
                result.append(dict(point, text=text))
        return result

    for edition in editions:
        end = edition['end']
        for record in edition['records']:
            key = canonical(record['url'])
            previous = records.get(key)
            merged = dict(previous or {})
            merged.update({k: v for k, v in record.items() if v or k not in merged})
            # A later title-only hit must not replace a useful, reviewed abstract.
            if (previous and previous.get('reading', {}).get('tier') in ('priority', 'reference')
                    and record.get('reading', {}).get('tier') == 'lead'):
                for field in ('reading', 'summary', 'why', 'outline'):
                    if field in previous:
                        merged[field] = previous[field]
            merged['first_seen'] = previous['first_seen'] if previous else end
            merged['anchor'] = previous['anchor'] if previous else record['id']
            merged['is_new'] = merged['first_seen'] == latest
            records[key] = merged
            aliases[record['id']] = merged['anchor']
        cores.append({'date': end, 'points': points(edition['analysis']['core'], 'core')})
        signal_points = points(edition['analysis']['signals'], 'signals')
        if signal_points:
            signals.append({'date': end, 'points': signal_points})
        edition_records = {r['id']: r for r in edition['records']}
        picks = {}
        for item in edition['analysis'].get('backreads', []):
            sources = item.get('sources', [])
            if len(sources) != 1:
                continue
            source = edition_records.get(sources[0], {})
            stamp = backread_date(source, date.fromisoformat(end), edition.get('lookback_days', 30))
            topic = item.get('topic') or next(iter(source.get('topics') or ()), None)
            if stamp and topic:
                picks.setdefault(topic, []).append(dict(item, source_date=stamp[0], date_label=stamp[1]))
        for topic in dict.fromkeys([*edition['active_topics'], *picks]):
            findings = (points(edition['analysis']['themes'].get(topic, []), topic)
                        if topic in edition['active_topics'] else [])
            if findings or topic in picks:
                themes.setdefault(topic, []).append({'date': end, 'points': findings, 'picks': picks.get(topic, [])})
    ordered = sorted(records.values(), key=lambda r: (r.get('published') or r['first_seen'], r['first_seen'], r['title'], r['url']))
    for number, record in enumerate(ordered, start=1):
        record['number'] = f'{number:03d}'
    numbers = {r['anchor']: r['number'] for r in ordered}
    groups = library_groups(ordered[::-1])
    topic_sections = []
    enabled = dict.fromkeys([*editions[-1]['topics'], *themes])
    group_insights(cores, ordered, aliases, enabled)
    group_insights(signals, ordered, aliases, enabled)
    library_slugs = {group['slug'] for group in groups}
    for topic in dict.fromkeys([*DIRECTIONS, *enabled]):
        if topic not in enabled:
            continue
        blocks = list(reversed(themes.get(topic, ())))
        current = blocks.pop(0) if blocks and blocks[0]['date'] == latest else None
        slug = direction_slug(topic)
        topic_sections.append(dict(anchor='theme-' + slug, slug=slug, label=DIRECTIONS.get(topic, topic),
                                   library='library-' + slug if slug in library_slugs else None,
                                   current=current, history=blocks))
    return dict(groups=groups, labels=PRIORITIES, topic_sections=topic_sections, title=TITLE, records=ordered[::-1], aliases=aliases, numbers=numbers, cores=cores[::-1],
                signals=signals[::-1],
                latest=editions[-1], editions=editions[::-1])
