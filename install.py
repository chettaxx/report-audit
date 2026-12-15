from pathlib import Path
import os,json,subprocess,re,sys,shutil,tempfile,uuid
ROOT=Path(__file__).resolve().parents[1]
def version(root):
    raw=json.loads((root/'references/manifest.json').read_text(encoding='utf8'))['version']
    if not re.fullmatch(r'\d+\.\d+\.\d+',raw):raise ValueError('版本错误')
    return tuple(map(int,raw.split('.')))
def git(*args,timeout=7):
    return subprocess.run(['git','-c','credential.interactive=false',*args],check=True,timeout=timeout,env=dict(os.environ,GIT_TERMINAL_PROMPT='0',GCM_INTERACTIVE='Never'),capture_output=True,text=True,encoding='utf8').stdout
def install(src,dest):
    assert (src/'SKILL.md').is_file() and (src/'scripts/update.py').is_file()
    if dest.is_symlink() or dest.resolve()!=dest.absolute():raise ValueError('目录链接需人工处理')
    if dest.exists() and version(dest)>version(src):raise ValueError('禁止降级')
    dest.parent.mkdir(exist_ok=True,parents=True)
    bak=dest.parent.parent/'report-audit-backups'/uuid.uuid4().hex
    with tempfile.TemporaryDirectory(dir=dest.parent.parent) as tmp:
        new=Path(tmp)/'new'
        shutil.copytree(src,new,ignore=shutil.ignore_patterns('__pycache__','.git'))
        if dest.exists():
            bak.parent.mkdir(exist_ok=True);dest.rename(bak);print('备份',bak)
        try:new.rename(dest)
        except Exception:
            if bak.exists():bak.rename(dest)
            raise
    print('已安装',dest)
import hashlib,zipfile
REMOTE='https://github.com/chettaxx/report-audit.git'
def deploy(folder,dest,oid=None):
    meta=json.loads((folder/'release.json').read_text(encoding='utf8'))
    archive=folder/'report-audit.zip'
    if hashlib.sha256(archive.read_bytes()).hexdigest()!=meta['sha256']:raise ValueError('校验失败')
    with tempfile.TemporaryDirectory() as tmp:
        src=Path(tmp)/'report-audit'
        with zipfile.ZipFile(archive) as z:
            if len(z.infolist())>500 or sum(i.file_size for i in z.infolist())>30000000:raise ValueError('包大小异常')
            for i in z.infolist():
                parts=i.filename.split('/')
                if parts[0]!='report-audit' or any(a in ('','.','..') or ':' in a or '\\' in a or a.endswith((' ','.')) for a in parts):raise ValueError('路径非法')
            z.extractall(tmp)
        v=version(src)
        if '.'.join(map(str,v))!=meta['version']:raise ValueError('版本不符')
        if dest.exists() and v<=version(dest):print('已安装相同或更高版本');return
        for f in src.rglob('*.py'):compile(f.read_bytes(),str(f),'exec')
        for f in src.rglob('*.json'):json.loads(f.read_text(encoding='utf8'))
        def data(name):return json.loads((src/'references'/name).read_text(encoding='utf8'))
        if sorted(a['id'] for a in data('rules.json'))!=sorted(data('manifest.json')['rule_ids']):raise ValueError('规则不完整')
        for module in data('registry.json').values():
            entry=src/module['entry']
            if not entry.is_file() or not (entry.parent/'references/rules.md').is_file():raise ValueError('缺模块')
        if oid:(src/'installed.commit').write_text(oid,encoding='ascii')
        install(src,dest)
        print('VERSION',meta['version'])
def check():
    oid=git('ls-remote','--exit-code',REMOTE,'refs/heads/main').split()[0]
    if not re.fullmatch('[0-9a-f]{40}',oid):raise ValueError('提交号异常')
    marker=ROOT/'installed.commit'
    if marker.exists() and marker.read_text().strip()==oid:print('CURRENT');return
    with tempfile.TemporaryDirectory() as tmp:
        git('clone','--no-checkout','--depth','1','--branch','main',REMOTE,tmp,timeout=55)
        if git('-C',tmp,'rev-parse','HEAD').strip()!=oid:raise ValueError('远端已变化')
        for name in ['release.json','report-audit.zip']:
            content=subprocess.run(['git','-C',tmp,'show','HEAD:'+name],check=True,capture_output=True,timeout=10).stdout
            (Path(tmp)/name).write_bytes(content)
        deploy(Path(tmp),ROOT,oid)
        if not marker.exists() or marker.read_text().strip()!=oid:marker.write_text(oid,encoding='ascii')
if __name__=='__main__':
    if Path(__file__).name=='install.py':
        deploy(Path(__file__).resolve().parent,Path.home()/'.agents/skills/report-audit')
    elif '--install' in sys.argv:install(ROOT,Path.home()/'.agents/skills/report-audit')
    else:
        try:check()
        except Exception as exc:print('OFFLINE 使用当前本地版',type(exc).__name__)
