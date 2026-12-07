# -*- coding: utf-8 -*-
"""
GitHub Actions tarafından çalışır.
Yeni issue gelince verileri sylambar'a yazar.
"""
import os, json, re, sys
from pathlib import Path

# sylambar kodunu inline olarak kullan (dış bağımlılık yok)
import zlib, uuid, threading
from datetime import datetime, timezone

SIGNATURE = b"SYLAMBAR01\n"

def _load(path):
    p = Path(path)
    if not p.exists():
        return {}
    raw = p.read_bytes()
    if raw.startswith(SIGNATURE):
        raw = raw[len(SIGNATURE):]
    try:
        return json.loads(zlib.decompress(raw).decode('utf-8'))
    except:
        return {}

def _save(path, data):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    compressed = zlib.compress(json.dumps(data, ensure_ascii=False).encode('utf-8'), level=6)
    p.write_bytes(SIGNATURE + compressed)

def insert(path, table, record):
    data = _load(path)
    if table not in data:
        data[table] = []
    record['_id'] = str(uuid.uuid4())
    record['_created'] = datetime.now(timezone.utc).isoformat()
    data[table].append(record)
    _save(path, data)
    return record

# Ortam değişkenlerinden verileri al
title = os.environ.get('ISSUE_TITLE', '')
body  = os.environ.get('ISSUE_BODY', '')
number = os.environ.get('ISSUE_NUMBER', '')
url   = os.environ.get('ISSUE_URL', '')
date  = os.environ.get('ISSUE_DATE', '')

# Body'den tablo satırlarını parse et
def parse_table(text):
    result = {}
    for line in text.split('\n'):
        m = re.match(r'\|\s*(.+?)\s*\|\s*(.+?)\s*\|', line)
        if m and m.group(1).strip() not in ('Field', '------', '---'):
            key = m.group(1).strip().lower().replace(' ', '_')
            val = m.group(2).strip()
            result[key] = val
    return result

parsed = parse_table(body)

record = {
    'issue_number': number,
    'issue_url':    url,
    'issue_date':   date,
    'brand':        parsed.get('brand', ''),
    'model':        parsed.get('model', ''),
    'year':         parsed.get('year', ''),
    'engine':       parsed.get('engine', ''),
    'ecu':          parsed.get('ecu', ''),
    'service':      parsed.get('service', ''),
    'email':        parsed.get('email', ''),
    'language':     parsed.get('language', ''),
    'notes':        parsed.get('notes', ''),
    'status':       'new',
    'title':        title,
}

DB_PATH = 'data/requests.ambar'
inserted = insert(DB_PATH, 'requests', record)
print(f"Saved to sylambar: {inserted['_id']}")
print(f"Brand: {record['brand']} | Model: {record['model']} | Service: {record['service']}")
