"""Apply the 16 recorded additions to the hash-pinned Sparks certificate.

Use --fetch to retrieve the source when absent. Verification is separate:
python3 src/verify_certificate.py theory/sparks_internal_candidate.json \
    --compare literature/sparks_c11_certificate.json
"""
import argparse
import hashlib
import json
import shutil
import subprocess
from urllib.error import URLError
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch', action='store_true')
    args = parser.parse_args()
    patch = json.loads((ROOT/'data/c11_patch.json').read_text())
    source = ROOT/'literature/sparks_c11_certificate.json'
    if not source.exists():
        if not args.fetch:
            raise SystemExit('Pinned baseline is absent; run with --fetch.')
        try:
            with urlopen(patch['baseline_url'], timeout=60) as response:
                raw = response.read()
        except URLError:
            # Some macOS Python distributions lack the system CA bundle.
            # curl uses its normal certificate validation; TLS is never disabled.
            if not shutil.which('curl'):
                raise SystemExit('HTTPS download failed; fetch the pinned URL manually.')
            raw = subprocess.run(['curl', '--fail', '--location', '--silent',
                                  '--show-error', '--max-time', '60', patch['baseline_url']],
                                 capture_output=True, check=True).stdout
        if hashlib.sha256(raw).hexdigest() != patch['baseline_sha256']:
            raise SystemExit('Downloaded baseline hash mismatch; nothing written.')
        source.parent.mkdir(parents=True, exist_ok=True)
        source.write_bytes(raw)
    raw = source.read_bytes()
    if hashlib.sha256(raw).hexdigest() != patch['baseline_sha256']:
        raise SystemExit('Baseline hash mismatch.')
    cert = json.loads(raw)
    if cert['M'] != patch['baseline_M'] or cert['dimension'] != patch['dimension']:
        raise SystemExit('Unexpected baseline metadata.')
    for addition in patch['additions']:
        row = cert['tables'][addition['table']][addition['row']]
        if addition['tuple'] in row:
            raise SystemExit('Patch contains a duplicate rectangle.')
        row.append(addition['tuple'])
    cert['M'] = patch['candidate_M']
    cert['incumbent_M'] = patch['baseline_M']
    cert['incumbent_dimension'] = patch['dimension']
    cert['Lnum'] = patch['strict_lower_numerator']
    cert['Lden'] = patch['strict_lower_denominator']
    encoded = (json.dumps(cert, separators=(',', ':'))+'\n').encode()
    if hashlib.sha256(encoded).hexdigest() != patch['candidate_sha256']:
        raise SystemExit('Generated certificate hash mismatch.')
    output = ROOT/'theory/sparks_internal_candidate.json'
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(encoded)
    print('Built:',output.relative_to(ROOT))
    print('SHA256:',patch['candidate_sha256'])
    print('Run the separate exact verifier before using the bound.')


if __name__ == '__main__': main()
