"""Repeatable local web launcher; one server serves both built website and API."""
import argparse
import hashlib
import json
import os
import shutil
import socket
import subprocess
import sys
import time
import urllib.request
import venv
import webbrowser
from contextlib import contextmanager
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
BACKEND=ROOT/'server'/'backend'
RUNTIME=ROOT/'.local-runtime'
URL='http://127.0.0.1:5000'


@contextmanager
def launcher_guard():
    """Serialize double-clicks; the OS releases the lock even after a crash."""
    RUNTIME.mkdir(exist_ok=True)
    if os.name!='nt':
        yield
        return
    import msvcrt
    with (RUNTIME/'launcher.lock').open('a+b') as lock:
        if lock.tell()==0:lock.write(b'0');lock.flush()
        deadline=time.monotonic()+120
        while True:
            try:
                lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
                break
            except OSError:
                if time.monotonic()>deadline:raise RuntimeError('另一个启动器仍在准备环境，请等待它完成后重试。')
                time.sleep(.2)
        try:yield
        finally:
            lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)


def health():
    try:
        with urllib.request.urlopen(URL+'/api/system/health',timeout=2) as response:
            return json.load(response).get('application')=='pv-review'
    except Exception:
        return False


def stop():
    file=RUNTIME/'server.pid'
    if not file.exists():
        print('没有本启动器创建的进程记录。');return
    pid=int(file.read_text())
    if os.name=='nt':
        # Verify PID still belongs to this workspace's Python before terminating.
        result=subprocess.run(['powershell','-NoProfile','-Command',f'(Get-CimInstance Win32_Process -Filter "ProcessId={pid}").CommandLine'],capture_output=True,text=True,encoding='utf-8',errors='replace')
        if str(BACKEND).lower() not in result.stdout.lower() or 'pv_app.py' not in result.stdout:
            print('进程不存在或不属于本工作区，未终止其他程序。');file.unlink(missing_ok=True);return
        subprocess.run(['taskkill','/PID',str(pid),'/T','/F'],check=False)
    else:
        os.kill(pid,15)
    file.unlink(missing_ok=True)
    for _ in range(30):
        if not health():break
        time.sleep(.2)
    print('本地服务已停止，项目数据保留。')


def ensure_frontend():
    npm=shutil.which('npm.cmd' if os.name=='nt' else 'npm')
    source=list((ROOT/'frontend'/'src').rglob('*'))+[ROOT/'frontend'/'index.html',ROOT/'frontend'/'vite.config.ts',ROOT/'frontend'/'package-lock.json']
    source += list((ROOT/'frontend'/'public').rglob('*'))
    index=ROOT/'frontend'/'dist'/'index.html'
    needs_build=not index.exists() or any(p.is_file() and p.stat().st_mtime>index.stat().st_mtime for p in source)
    if needs_build:
        if not npm:raise RuntimeError('未找到 npm，请先安装 Node.js 22.12 以上版本。')
        if not (ROOT/'frontend'/'node_modules').exists():
            subprocess.run([npm,'ci','--no-audit','--no-fund'],cwd=ROOT/'frontend',check=True)
        subprocess.run([npm,'run','build'],cwd=ROOT/'frontend',check=True)


def ensure_backend():
    python=BACKEND/'.venv'/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
    created=not python.exists()
    if created:
        print('首次启动：创建 Python 环境并安装依赖。')
        venv.EnvBuilder(with_pip=True).create(BACKEND/'.venv')
    config=BACKEND/'.venv'/'pyvenv.cfg'
    inherited=config.exists() and 'include-system-site-packages = true' in config.read_text(encoding='utf-8')
    if inherited:
        config.write_text(config.read_text(encoding='utf-8').replace('include-system-site-packages = true','include-system-site-packages = false'),encoding='utf-8')
    requirements=BACKEND/'requirements-pv.txt'
    constraints=BACKEND/'requirements-pv.lock.txt'
    signature=hashlib.sha256(requirements.read_bytes()+(constraints.read_bytes() if constraints.exists() else b'')).hexdigest()
    stamp=RUNTIME/'python-dependencies.signature'
    if created or inherited or not stamp.exists() or stamp.read_text()!=signature:
        stamp.unlink(missing_ok=True)
        install=[str(python),'-m','pip','install','-r',str(requirements)]
        if constraints.exists():install+=['-c',str(constraints)]
        subprocess.run(install,check=True)
        stamp.write_text(signature)
    return python


def launch(open_browser=True):
    RUNTIME.mkdir(exist_ok=True)
    python=ensure_backend()
    ensure_frontend()
    tracked=[BACKEND/'pv_app.py',*sorted((BACKEND/'routes').glob('*remote*.py')),*sorted((BACKEND/'services').glob('pv_*.py')),BACKEND/'routes'/'geo_audit.py',BACKEND/'routes'/'geo_workflow.py']
    signature=hashlib.sha256(b''.join(p.read_bytes() for p in tracked)).hexdigest()
    stamp=RUNTIME/'backend.signature'
    if health():
        if stamp.exists() and stamp.read_text()==signature:
            print('本地服务已经在运行：'+URL)
            if open_browser:webbrowser.open(URL)
            return
        if not (RUNTIME/'server.pid').exists():
            raise RuntimeError('有其他入口启动的光域服务，请先关闭该服务再运行此启动器。')
        stop()
    with socket.socket() as sock:
        if sock.connect_ex(('127.0.0.1',5000))==0:
            raise RuntimeError('5000 端口被其他服务占用，请关闭对应服务后重试。')
    with (RUNTIME/'backend.stdout.log').open('a',encoding='utf-8') as out,(RUNTIME/'backend.stderr.log').open('a',encoding='utf-8') as err:
        flags=subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.DETACHED_PROCESS if os.name=='nt' else 0
        proc=subprocess.Popen([str(python),'-X','utf8','-u',str(BACKEND/'pv_app.py')],cwd=BACKEND,stdin=subprocess.DEVNULL,stdout=out,stderr=err,creationflags=flags,start_new_session=os.name!='nt')
    (RUNTIME/'server.pid').write_text(str(proc.pid))
    for _ in range(100):
        if health():
            stamp.write_text(signature)
            print('光域已就绪：'+URL+'\n可重复启动；关闭网页不会停止服务，使用“停止光域.cmd”结束。')
            if open_browser:webbrowser.open(URL)
            return
        if proc.poll() is not None:raise RuntimeError('服务启动失败，请查看 .local-runtime/backend.stderr.log')
        time.sleep(.2)
    raise RuntimeError('服务启动超时，请查看 .local-runtime 下的日志。')


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--stop',action='store_true');parser.add_argument('--no-browser',action='store_true');args=parser.parse_args()
    try:
        with launcher_guard():
            stop() if args.stop else launch(not args.no_browser)
    except Exception as e:
        print('启动器：'+str(e));sys.exit(1)
