const fs = require('node:fs');
const {join} = require('node:path');
const {createHash} = require('node:crypto');
const {spawnSync} = require('node:child_process');
const manifest = require('./runtime.json');

function run(exe, args, options = {}) {
  const result = spawnSync(exe, args, {stdio:'inherit', windowsHide:true, ...options});
  if (result.error) throw result.error;
  if (result.status !== 0) throw new Error(exe + ' exited with ' + result.status);
}
function sha(data) {
  return createHash('sha256').update(data).digest('hex');
}
function check(dir) {
  const opt = {cwd: dir, stdio: ['ignore', 'ignore', 'inherit']};
  run(join(dir, 'python/python.exe'), ['-I', '-B', '-c',
    'from PIL import Image, features; import sys; sys.exit(0 if all(features.check(x) for x in ("jpg","zlib","webp","avif")) else 1)'], opt);
  for (const name of ['pngquant','oxipng'])
    run(join(dir, name, name+'.exe'), ['--version'], opt);
}
function python(dir) {
  return join(dir,process.platform==='win32'?'python/python.exe':'venv/bin/python');
}
function setup() {
  if (process.platform !== 'win32') {
    const dir=join(require('node:os').homedir(),'.cache','codex-image-compression','pillow-12.3.0');
    fs.mkdirSync(dir,{recursive:true});
    if(!fs.existsSync(python(dir)))run('python3',['-m','venv',join(dir,'venv')],{cwd:dir,stdio:['ignore','inherit','inherit']});
    if(!fs.existsSync(join(dir,'ready'))){
      run(python(dir),['-I','-m','pip','install','--only-binary=:all:','Pillow==12.3.0'],{cwd:dir,stdio:['ignore',2,2]});
    }
    run(python(dir),['-I','-c','from PIL import Image,features; assert all(features.check(x) for x in ("jpg","zlib","webp","avif"))']);
    if(!fs.existsSync(join(dir,'ready')))fs.writeFileSync(join(dir,'ready'),'ok');
    return dir;
  }
  if (process.arch !== 'x64') throw new Error('Use x64 Node.js on Windows.');
  const base = join(process.env.LOCALAPPDATA, 'CodexImageCompression');
  const root = join(base, sha(JSON.stringify(manifest)).slice(0,16));
  if (fs.existsSync(root)) {
    check(root);
    return root;
  }
  fs.mkdirSync(base, {recursive:true});
  const stage = fs.mkdtempSync(join(base,'setup-'));
  const system = join(process.env.SystemRoot,'System32');
  try {
    for (const pkg of manifest) {
      console.error('Preparing '+pkg.name+'...');
      const zip = join(stage, pkg.name+'.zip');
      run(join(system,'curl.exe'), ['-q','--fail','--silent','--show-error','--location',
        '--proto','=https','--proto-redir','=https','--retry','2','--max-time','180',
        '--output',zip,pkg.url], {cwd:stage});
      if (sha(fs.readFileSync(zip)) !== pkg.sha256)
        throw new Error('SHA-256 mismatch for '+pkg.name+'. Check for a skill update.');
      const dest = join(stage,pkg.folder);
      fs.mkdirSync(dest,{recursive:true});
      run(join(system,'tar.exe'), ['-xf',zip,'-C',dest], {cwd:stage});
      fs.unlinkSync(zip);
      if (pkg.rename) fs.renameSync(join(stage,pkg.rename),join(stage,pkg.name));
    }
    check(stage);
    try { fs.renameSync(stage,root); }
    catch (err) {
      if (!fs.existsSync(root)) throw err;
      check(root);
    }
    return root;
  } finally {
    if (fs.existsSync(stage)) fs.rmSync(stage,{recursive:true,force:true});
  }
}
module.exports = {setup,run};
if (require.main === module) {
  try {
    const dir = setup();
    const args = process.argv.slice(2);
    if (args.length === 1 && args[0] === '--setup') console.log('Runtime ready: '+dir);
    else run(python(dir), ['-I','-B',join(__dirname,'compress.py'),...args],
      {env:{...process.env, IMAGE_COMPRESSION_TOOLS:dir}});
  } catch (e) { console.error(e.message); process.exitCode = 1; }
}
