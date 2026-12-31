// Turns the single relocatable object clang writes into a complete module.
// One translation unit needs no symbol resolution: clang already lays its data out
// from address zero and fills in every address. What is left is to own the memory
// and the stack pointer, and to leave out the zero pages.
const PAGE=65536,STACK=65536

export function link(object){
  let at=8
  const text=new TextDecoder(),byte=()=>object[at++]
  function leb(){
    let v=0,s=0,b
    do{b=byte();v+=(b&127)*2**s;s+=7}while(b&128)
    return v
  }
  function signed(){
    let v=0,s=0,b
    do{b=byte();v|=(b&127)<<s;s+=7}while(b&128)
    return s<32&&b&64?v|-1<<s:v
  }
  const name=()=>{const n=leb();return text.decode(object.subarray(at,at+=n))}
  const num=v=>{const out=[];do{const b=v&127;v=Math.floor(v/128);out.push(v?b|128:b)}while(v);return out}
  const int=v=>{const out=[];for(;;){const b=v&127;v>>=7;if(v===0&&!(b&64)||v===-1&&b&64){out.push(b);return out}out.push(b|128)}}
  const str=s=>{const b=new TextEncoder().encode(s);return [...num(b.length),...b]}
  const sections=new Map()
  while(at<object.length){
    const id=byte(),size=leb(),start=at
    let key=id
    if(id===0)key=name()
    sections.set(key,{start:at,end:start+size})
    at=start+size
  }
  const body=id=>{const s=sections.get(id);return object.subarray(s.start,s.end)}
  // Imports: memory and stack pointer become ours, WebGL calls stay.
  const imports=[]
  at=sections.get(2).start
  for(let n=leb();n--;){
    const start=at,module=name(),field=name(),kind=byte()
    if(kind===0){
      leb()
      if(module==='env')throw Error('Unresolved function '+field)
      imports.push(object.subarray(start,at))
    }else if(kind===1||kind===2){
      // An unused function table is declared by default. Validation fails if a call needs it.
      if(kind===1)at++
      if(byte()&1){leb();leb()}else leb()
    }
    else if(kind===3){
      at+=2
      if(field!=='__stack_pointer')throw Error('Unexpected global '+field)
    }else throw Error('Unexpected import '+field)
  }
  // Global objects are filled in by at most one function, which becomes the start function.
  let start
  if(sections.has('linking')){
    const symbols=[],end=sections.get('linking').end
    at=sections.get('linking').start;leb()
    while(at<end){
      const part=byte(),size=leb(),next=at+size
      if(part===6){
        const n=leb()
        if(n>1)throw Error('Expected one initialiser')
        if(n){leb();start=leb()}
      }else if(part===8)for(let n=leb();n--;){
        const kind=byte(),flags=leb()
        if(kind===1){name();if(!(flags&16)){leb();leb();leb()};symbols.push(null)}
        else{symbols.push(leb());if(kind!==3&&(!(flags&16)||flags&64))name()}
      }
      at=next
    }
    if(start!==undefined)start=symbols[start]
  }
  // Data: keep the runs that hold something.
  const chunks=[]
  let top=0
  at=sections.get(11).start
  for(let n=leb();n--;){
    if(byte()!==0||byte()!==0x41)throw Error('Unexpected data segment')
    const base=signed();byte()
    const size=leb(),end=at+size
    top=Math.max(top,base+size)
    while(at<end){
      while(at<end&&!object[at])at++
      let stop=at,zeros=0
      while(stop<end&&zeros<24){zeros=object[stop]?0:zeros+1;stop++}
      if(at<end)chunks.push([base+size-(end-at),object.subarray(at,stop-zeros)])
      at=stop
    }
  }
  const stack=Math.ceil(top/16)*16+STACK,pages=Math.ceil(stack/PAGE)
  const parts=[Uint8Array.of(0,0x61,0x73,0x6d,1,0,0,0)]
  const section=(id,...bytes)=>{
    const size=bytes.reduce((n,b)=>n+b.length,0)
    parts.push(Uint8Array.of(id,...num(size)),...bytes.map(b=>Uint8Array.from(b)))
  }
  section(1,body(1))
  section(2,num(imports.length),...imports)
  section(3,body(3))
  section(5,[1,1,...num(pages),...num(pages)])
  section(6,[1,0x7f,1,0x41,...int(stack),0x0b])
  at=sections.get(7).start
  const exports=leb()
  section(7,num(exports+1),object.subarray(at,sections.get(7).end),str('memory'),[2,0])
  if(start!==undefined)section(8,num(start))
  section(10,body(10))
  section(11,num(chunks.length),...chunks.flatMap(([base,data])=>[[0,0x41,...int(base),0x0b,...num(data.length)],data]))
  return {module:Buffer.concat(parts),pages}
}
