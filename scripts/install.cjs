#!/usr/bin/env node
const {setup,run} = require('./run.cjs');
try {
  const args = process.argv.slice(2);
  if (args.some(arg => arg !== '-g' && arg !== '--global'))
    throw new Error('Use no options for this project or -g for all projects.');
  if (!process.env.npm_execpath) throw new Error('Run this installer using npx.');
  const dir = setup();
  console.log('Runtime ready: '+dir);
  run(process.execPath,[process.env.npm_execpath,'exec','--yes','--package=skills@1.11.0','--',
    'skills','add','joewebkid/image-compression','-a','codex','--copy',...args]);
} catch (e) { console.error(e.message); process.exitCode=1; }
