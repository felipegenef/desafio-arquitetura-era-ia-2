"""Pareamento por ID; o relatório da tag é somente leitura."""
import json
from run import ROOT, run


def gate():
    baseline = json.loads((ROOT / 'baselines/v1-baseline.json').read_text())
    current = run()
    failures = 0
    for name in sorted(baseline.keys() | current.keys()):
        old = baseline.get(name, {})
        new = current.get(name, {})
        before = old.get('status', 'NEW')
        now = new.get('status', 'MISSING')
        incident = old.get('incident') or new.get('incident')
        # Somente falhas conhecidas, não críticas, podem permanecer abertas.
        allowed = now == 'PASS' or (now == before == 'FAIL' and not incident)
        if not allowed:
            failures += 1
        reason = new.get('reason', 'item ausente')
        print(f'{name} {incident or ""} baseline={before} agora={now} {reason}')
    print(f'Gate: {failures} reprovações em {len(current)} itens')
    return int(failures != 0)


if __name__ == '__main__':
    raise SystemExit(gate())
