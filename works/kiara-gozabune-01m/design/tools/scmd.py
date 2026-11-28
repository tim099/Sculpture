# 共用 Python CLI 呼叫輔助（避免 PowerShell 引號吞字）
import json, subprocess, sys


def call(op, **args):
    cmd = ['senate', 'cmd', 'sculpture', '--arg', f'op={op}', '--arg', 'persona=kiara']
    for k, v in args.items():
        if isinstance(v, (dict, list)):
            v = json.dumps(v, ensure_ascii=False, separators=(',', ':'))
        cmd.extend(['--arg', f'{k}={v}'])
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode != 0:
        raise RuntimeError(f'{op} {args} failed (rc={r.returncode}):\n{r.stdout}\n{r.stderr}')
    return r.stdout
