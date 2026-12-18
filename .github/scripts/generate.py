import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REQUIRED = ['gen_customer1.py', 'gen_customer2.py', 'gen_admin1.py', 'gen_admin2.py']

for s in REQUIRED:
    p = os.path.join(HERE, s)
    if not os.path.exists(p):
        raise SystemExit(f'❌ Missing {s}')
    print(f'▶ Running {s}')
    subprocess.check_call([sys.executable, p])

print('✅ Generation complete')
