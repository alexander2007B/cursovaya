"""Local full-stack launcher; uses only the standard library before setup."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PYTHON = ROOT / '.venv' / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')


def run(command, **kwargs):
    subprocess.run([str(x) for x in command], cwd=ROOT, check=True, **kwargs)


def main():
    parser = argparse.ArgumentParser(description='NORDÉ: Python + local MongoDB')
    parser.add_argument('--setup', action='store_true', help='Install dependencies and add missing local demo data')
    args = parser.parse_args()
    if sys.version_info < (3, 12):
        raise SystemExit('Install Python 3.12 or newer.')
    if not shutil.which('docker'):
        raise SystemExit('Install and start Docker Desktop, then run this command again.')
    run(['docker', 'info'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if not PYTHON.exists():
        if not args.setup:
            raise SystemExit('First run: python scripts/local.py --setup')
        run([sys.executable, '-m', 'venv', ROOT / '.venv'])
    if args.setup:
        run([PYTHON, '-m', 'pip', 'install', '-r', 'requirements.txt'])
        run([PYTHON, 'scripts/setup.py'])
    elif not (ROOT / '.env').exists():
        raise SystemExit('First run: python scripts/local.py --setup')
    # Never replace an existing .env or silently seed an external database.
    run([PYTHON, '-c', '''from dotenv import load_dotenv
import os
from urllib.parse import urlsplit
load_dotenv()
u=urlsplit(os.environ.get("MONGODB_URI", ""))
assert os.environ.get("APP_MODE")=="full", "Set APP_MODE=full in .env"
assert os.environ.get("APP_ENV")=="development", "Local launcher requires APP_ENV=development"
assert u.hostname in ("127.0.0.1", "localhost") and u.port in (None,27017), "Local launcher requires local MongoDB on port 27017"
'''])
    run(['docker', 'compose', 'up', '-d', '--wait', '--wait-timeout', '180', 'mongo'])
    if args.setup:
        run([PYTHON, '-m', 'norde.seed', '--allow-demo'])
        print('Setup complete. Start the site: python scripts/local.py', flush=True)
        return
    print('Opening local full version. Address: http://localhost:3000 (unless PORT differs in .env). Ctrl+C stops the site.', flush=True)
    run([PYTHON, 'app.py'])


if __name__ == '__main__':
    try:
        main()
    except subprocess.CalledProcessError as exc:
        raise SystemExit(f'Command failed ({exc.returncode}). Check the message above. Docker Desktop must be running.')
    except KeyboardInterrupt:
        pass
