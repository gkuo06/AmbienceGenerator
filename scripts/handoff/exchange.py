"""Immutable snapshots. Only a validated completion record makes a manifest visible."""
from datetime import datetime
import re

from core import (HEX, STAMP, available, child, copy, digest, encode, fingerprint,
                  load, placeholder, require, safe, save, space, uid, utc, validate_path)
from assets import check_destinations, contents, protected

SCHEMA = 'winter-cafe-handoff/1'


def object_path(cfg, sha):
    require(isinstance(sha, str) and HEX.fullmatch(sha), 'Invalid object SHA-256')
    return child(cfg.exchange, f'Objects/{sha[:2]}/{sha}')


def unique(files):
    result = {}
    for name, item in files.items():
        sha = item['sha256']
        require(sha not in result or result[sha][1] == item['bytes'], 'Inconsistent object sizes')
        result[sha] = (name, item['bytes'])
    return result


def make_manifest(cfg, state, files, parent, milestone, blender):
    data = dict(schema=SCHEMA, nonce=uid(), createdUTC=utc(), computer=cfg.computer,
                parent=parent, project=state['project'], branch=state['branch'],
                commit=state['commit'], milestone=milestone, blender=blender, files=files)
    data['id'] = fingerprint(encode(data))
    return data


def validate(manifest, project, branch, identifier):
    require(isinstance(manifest, dict) and set(manifest) == {
        'schema', 'id', 'nonce', 'createdUTC', 'computer', 'parent', 'project', 'branch',
        'commit', 'milestone', 'blender', 'files'}, 'Malformed handoff manifest')
    body = dict(manifest)
    require(body.pop('id') == identifier == fingerprint(encode(body)), 'Manifest hash mismatch')
    require(manifest['schema'] == SCHEMA and manifest['project'] == project,
            'Wrong project or handoff schema. Check the exchange and Git remote.')
    require(manifest['branch'] == branch, 'Wrong Git branch. Switch to ' + str(manifest['branch']))
    parent = manifest['parent']
    require(parent is None or HEX.fullmatch(parent), 'Invalid parent')
    require(re.fullmatch('[0-9a-f]{40}|[0-9a-f]{64}', manifest['commit']), 'Invalid Git commit')
    require(STAMP.fullmatch(manifest['computer']) and STAMP.fullmatch(manifest['milestone'])
            and isinstance(manifest['blender'], str) and re.fullmatch('[a-f0-9]{32}', manifest['nonce']),
            'Invalid handoff identity')
    require(datetime.fromisoformat(manifest['createdUTC']).utcoffset().total_seconds() == 0,
            'Invalid UTC timestamp')
    files = manifest['files']
    require(isinstance(files, dict), 'Expected an asset map')
    seen = set()
    for name, item in files.items():
        validate_path(name)
        require(name.casefold() not in seen, f'Duplicate Windows filename {name}')
        seen.add(name.casefold())
        require(isinstance(item, dict) and set(item) == {'bytes', 'sha256', 'classification', 'provenance'}
                and type(item['bytes']) is int and item['bytes'] >= 0
                and HEX.fullmatch(item['sha256']) and item['classification'] in ('required', 'optional'),
                f'Invalid record {name}')
        validate_path(item['provenance'])
    unique(files)


def marker(manifest):
    return dict(schema=SCHEMA, id=manifest['id'], parent=manifest['parent'],
                sha256=fingerprint(encode(manifest)), complete=True)


def metadata(path, hydrate):
    available(path, hydrate)
    require(path.stat().st_size <= 64 * 1024 * 1024, f'Oversize exchange record {path}')
    return load(path)


def accepted(cfg, state):
    if not safe(cfg.accepted).exists():
        return None, {}
    record = load(cfg.accepted)
    m = record['manifest']
    validate(m, state['project'], state['branch'], m['id'])
    return m, record['retained']


def discover(cfg, state, base, hydrate=False, resume_id=None):
    """Walk immutable parent links. Never infer precedence from clocks or directory order."""
    require(cfg.exchange, 'No exchange selected. Run handoff:init -- --exchange <absolute path>.')
    records = child(cfg.exchange, 'Handoffs')
    graph = {}
    for path in sorted(records.glob('*.json')):
        key = path.stem
        require(HEX.fullmatch(key), f'Unexpected or conflicted handoff record {path.name}')
        record = metadata(path, hydrate)
        manifest_path = child(cfg.exchange, f'Manifests/{key}.json')
        manifest = metadata(manifest_path, hydrate)
        validate(manifest, state['project'], state['branch'], key)
        require(record == marker(manifest) and digest(manifest_path) == record['sha256'], f'Incomplete or corrupt handoff record {key}')
        graph[key] = manifest
    pending = {p.stem for p in child(cfg.exchange, 'Manifests').glob('*.json')} - graph.keys()
    pending.discard(resume_id)
    require(not pending, 'Incomplete transfer. No completed handoff record for '
            f'{sorted(pending)}. Wait for sync or retry send on the original computer.')
    if base:
        require(base['id'] in graph, 'Last accepted handoff is absent. Check the account and wait for sync.')
    if not graph:
        return None
    parents = {m['parent'] for m in graph.values() if m['parent']}
    missing = parents - graph.keys()
    require(not missing, f'Incomplete transfer. Waiting for parent records {sorted(missing)}')
    tips = graph.keys() - parents
    require(len(tips) == 1, 'Divergent handoff histories. Pause both writers, preserve both versions '
            f'and reconcile in a separate exchange. Tips {sorted(tips)}')
    tip = next(iter(tips))
    visited = set()
    cursor = tip
    while cursor:
        require(cursor not in visited, 'Invalid handoff cycle')
        visited.add(cursor)
        cursor = graph[cursor]['parent']
    require(len(visited) == len(graph), 'Disconnected handoff history')
    return graph[tip]


def check_payload(cfg, files):
    check_destinations(cfg, files)
    pins, _ = protected(cfg.root)
    for name, sha in pins.items():
        item = files.get(name)
        require(item and item['sha256'] == sha and item['classification'] == 'required',
                f'Approved asset missing or changed in handoff: {name}. Check the matching Git release.')


def inspect_objects(cfg, files, verify=False, hydrate=False):
    missing, offline, corrupt = [], [], []
    missing_size = offline_size = 0
    for sha, (name, size) in unique(files).items():
        p = object_path(cfg, sha)
        if not p.exists():
            missing.append(name)
            missing_size += size
        elif placeholder(p) and not hydrate:
            offline.append(name)
            offline_size += size
        elif not p.is_file() or p.stat().st_size != size or (verify and digest(p) != sha):
            corrupt.append(name)
    return dict(missing=missing, placeholders=offline, corrupt=corrupt,
                missingBytes=missing_size, placeholderBytes=offline_size)


def ready_objects(info):
    require(not info['corrupt'], f"Corrupted object hashes or lengths: {info['corrupt']}. "
            'Recover from a verified copy. Never overwrite an exchange object.')
    require(not info['placeholders'], f"Unreadable placeholders: {info['placeholders']}. "
            'Select Always keep on this device or retry receive with --hydrate.')
    require(not info['missing'], f"Incomplete transfer. Missing objects: {info['missing']}. Wait and retry.")


def prepare_objects(cfg, files):
    info = inspect_objects(cfg, files)
    require(not info['corrupt'] and not info['placeholders'],
            f'Unavailable objects. Resolve corruption or pin files locally before sending: {info}')
    require(space(cfg.exchange) >= info['missingBytes'], 'Insufficient free space on exchange volume')
    for sha, (name, size) in unique(files).items():
        p = object_path(cfg, sha)
        if not p.exists():
            try:
                copy(child(cfg.root, name), p, sha)
            except FileExistsError:
                pass  # A second publisher may have produced the same content.
        available(p)
        require(p.stat().st_size == size and digest(p) == sha, f'Corrupted exchange object {sha}')


def pending_send(cfg, state):
    path = safe(cfg.home / 'prepared.json')
    if not path.is_file():
        return None
    manifest = load(path)
    key = manifest['id']
    require(HEX.fullmatch(key), 'Invalid draft identifier')
    visible = child(cfg.exchange, f'Manifests/{key}.json')
    completed = child(cfg.exchange, f'Handoffs/{key}.json')
    if visible.is_file() and not completed.exists():
        validate(manifest, state['project'], state['branch'], key)
        require(metadata(visible, False) == manifest and digest(visible) == marker(manifest)['sha256'],
                'Incomplete publication differs from the local draft. Preserve both copies.')
        return manifest
    return None


def publish_handoff(cfg, manifest, resume=False):
    key = manifest['id']
    if not resume:
        save(cfg.home / 'prepared.json', manifest, replace=True)
        save(child(cfg.exchange, f'Manifests/{key}.json'), manifest)
    else:
        require(digest(child(cfg.exchange, f'Manifests/{key}.json')) == marker(manifest)['sha256'],
                'Draft changed during publication')
    save(child(cfg.exchange, f'Handoffs/{key}.json'), marker(manifest))


def matches_tip(cfg, state, base, expected, resume_id=None):
    latest = discover(cfg, state, base, resume_id=resume_id)
    require(latest == expected, 'Exchange changed during handoff. Check status and retry.')


def receipts(cfg, head):
    if not head:
        return []
    computers = set()
    directory = child(cfg.exchange, 'Receipts')
    for path in directory.glob(head['id'] + '-*.json'):
        if placeholder(safe(path)):
            continue
        item = metadata(path, False)
        if (item.get('schema') == SCHEMA and item.get('handoff') == head['id']
                and item.get('commit') == head['commit'] and item.get('verified') is True
                and item.get('exact') is True and item.get('computer') != head['computer']
                and STAMP.fullmatch(item.get('computer', ''))):
            computers.add(item['computer'])
    return sorted(computers)


def receipt(cfg, manifest, local):
    key = manifest['id']
    exact = contents(local) == contents(manifest['files'])
    record = dict(schema=SCHEMA, handoff=key, commit=manifest['commit'], computer=cfg.computer,
                  createdUTC=utc(), verified=True, exact=exact, assets=len(manifest['files']))
    name = key + '-' + uid() + '.json'
    save(child(cfg.home, 'receipts/' + name), record)
    save(child(cfg.exchange, 'Receipts/' + name), record)
    print('Receiving verification recorded.', 'Exact asset match.' if exact else
          'Local differences retained. This is not an exact-match receipt.')
