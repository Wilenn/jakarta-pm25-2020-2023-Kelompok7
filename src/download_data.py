"""Retrieve the four documented annual RSIG responses, sequentially.

No API key is required. An exact snapshot hash is checked before acceptance.
If upstream data change, the response is preserved separately for review.
"""
from pathlib import Path
from urllib.request import Request, urlopen
from datetime import datetime, timezone
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]


def main():
    manifest = json.loads((ROOT / 'metadata/download_manifest.json').read_text(encoding='utf-8'))
    raw = ROOT / 'data/raw'
    raw.mkdir(parents=True, exist_ok=True)
    log_path = raw / 'retrieval_log.json'
    log = json.loads(log_path.read_text(encoding='utf-8')) if log_path.exists() else []
    for entry in manifest:
        dest = raw / entry['filename']
        if dest.exists():
            digest = hashlib.sha256(dest.read_bytes()).hexdigest()
            if digest != entry['sha256']:
                raise ValueError(f'Local checksum differs: {dest.name}. Review it before continuing.')
            print(f'Cached and verified: {dest.name}', flush=True)
            continue
        print(f'Downloading {entry["year_wib"]}; this can take several minutes.', flush=True)
        request = Request(entry['url'], headers={'User-Agent': 'JakartaPM25-course-project/1.0'})
        with urlopen(request, timeout=600) as response:
            body = response.read()
        if not body.startswith(b'Timestamp(UTC)'):
            raise ValueError('The source did not return the expected TSV header.')
        digest = hashlib.sha256(body).hexdigest()
        event = {'filename': dest.name, 'retrieved_at_utc': datetime.now(timezone.utc).isoformat(),
                 'sha256': digest, 'bytes': len(body), 'matches_snapshot': digest == entry['sha256']}
        log.append(event)
        log_path.write_text(json.dumps(log, indent=2) + '\n', encoding='utf-8')
        if digest != entry['sha256']:
            changed = dest.with_suffix('.changed.tsv')
            changed.write_bytes(body)
            raise ValueError(f'Upstream snapshot changed; response saved as {changed.name}. '
                             'Review data, audit, and manifest together; do not silently replace the snapshot.')
        temp = dest.with_suffix('.part')
        temp.write_bytes(body)
        temp.replace(dest)
        print(f'Downloaded and verified: {dest.name}', flush=True)


if __name__ == '__main__':
    main()
