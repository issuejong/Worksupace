#!/bin/sh
set -eu
: "${WASI_SDK_PATH:?Set WASI_SDK_PATH to the WASI SDK root}"
"$WASI_SDK_PATH/bin/clang++" -std=c++17 -mexec-model=reactor -Wall -Wextra -Werror -ffast-math -O3 -flto -fno-exceptions -fno-rtti -Wl,--strip-all -Wl,--initial-memory=12582912 -Wl,--max-memory=12582912 -Wl,--export-memory renderer/renderer.cpp -o public/assets/walk.wasm
node --input-type=module -e "import fs from 'node:fs'; const m=new WebAssembly.Module(fs.readFileSync('public/assets/walk.wasm'));const i=WebAssembly.Module.imports(m);console.log('GL imports:',i.length,'Exports:',WebAssembly.Module.exports(m).map(a=>a.name));if(i.some(x=>x.module!=='gl'&&!(x.module==='wasi_snapshot_preview1'&&x.name==='random_get')))throw Error('Unexpected host imports')"
