// Object handles and memory views only. All GPU state, scheduling, shader source
// and drawing decisions live in the C++ WASM module.
export function host(gl,images){
  let memory
  const table=[null],decoder=new TextDecoder()
  const id=value=>{if(value==null)throw Error('WebGL allocation failed');return table.push(value)-1}
  const read=p=>{
    const u8=new Uint8Array(memory.buffer)
    return decoder.decode(u8.subarray(p,u8.indexOf(0,p)))
  }
  const drop=i=>{table[i]=null}
  const ext=gl.getExtension('EXT_texture_filter_anisotropic')
  const maxAniso=ext?gl.getParameter(ext.MAX_TEXTURE_MAX_ANISOTROPY_EXT):1
  function compile(kind,ptr){
    const s=gl.createShader(kind)
    gl.shaderSource(s,read(ptr));gl.compileShader(s)
    if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s))
    return s
  }
  return {connect:m=>{memory=m},imports:{
    wasi_snapshot_preview1:{random_get(p,n){crypto.getRandomValues(new Uint8Array(memory.buffer,p,n));return 0}},
    gl:{
    program(v,f){
      const p=gl.createProgram(),a=compile(gl.VERTEX_SHADER,v),b=compile(gl.FRAGMENT_SHADER,f)
      gl.attachShader(p,a);gl.attachShader(p,b);gl.linkProgram(p)
      gl.deleteShader(a);gl.deleteShader(b)
      if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p))
      return id(p)
    },
    use:i=>gl.useProgram(table[i]),
    uniform(i,p){const l=gl.getUniformLocation(table[i],read(p));return l?id(l):0},
    one:(i,x)=>gl.uniform1i(table[i],x),
    scalar:(i,x)=>gl.uniform1f(table[i],x),
    two:(i,x,y)=>gl.uniform2f(table[i],x,y),
    three:(i,x,y,z)=>gl.uniform3f(table[i],x,y,z),
    four:(i,x,y,z,w)=>gl.uniform4f(table[i],x,y,z,w),
    transform:(i,p)=>gl.uniformMatrix4fv(table[i],false,new Float32Array(memory.buffer,p,16)),
    palette:(i,p,n)=>gl.uniformMatrix4fv(table[i],false,new Float32Array(memory.buffer,p,16*n)),
    newArray:()=>id(gl.createVertexArray()),
    bindArray:i=>gl.bindVertexArray(table[i]),
    newBuffer:()=>id(gl.createBuffer()),
    buffer:(t,i)=>gl.bindBuffer(t,table[i]),
    data:(t,n,p,h)=>gl.bufferData(t,new Uint8Array(memory.buffer,p,n),h),
    attr(i,n,t,normalized,stride,byteOffset,divisor){
      gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,n,t,!!normalized,stride,byteOffset)
      gl.vertexAttribDivisor(i,divisor)
    },
    newTexture:()=>id(gl.createTexture()),
    active:t=>gl.activeTexture(t),
    bind:(t,i)=>gl.bindTexture(t,table[i]),
    param:(t,k,x)=>gl.texParameteri(t,k,x),
    allocate:(t,fmt,w,h,format,type)=>gl.texImage2D(t,0,fmt,w,h,0,format,type,null),
    picture(t,fmt,i,flip){
      gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,!!flip)
      gl.texImage2D(t,0,fmt,gl.RGBA,gl.UNSIGNED_BYTE,images[i])
      gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false)
    },
    mipmaps:t=>gl.generateMipmap(t),
    anisotropy:(t,n)=>{if(ext)gl.texParameterf(t,ext.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(maxAniso,n))},
    deleteTexture:i=>{gl.deleteTexture(table[i]);drop(i)},
    newFbo:()=>id(gl.createFramebuffer()),fbo:i=>gl.bindFramebuffer(gl.FRAMEBUFFER,table[i]),
    attach:(a,t,i)=>gl.framebufferTexture2D(gl.FRAMEBUFFER,a,t,table[i],0),
    depthOnly:()=>{gl.drawBuffers([gl.NONE]);gl.readBuffer(gl.NONE)},
    check(){const x=gl.checkFramebufferStatus(gl.FRAMEBUFFER);if(x!==gl.FRAMEBUFFER_COMPLETE)throw Error('FBO '+x)},
    deleteFbo:i=>{gl.deleteFramebuffer(table[i]);drop(i)},
    clearColor:(r,g,b,a)=>gl.clearColor(r,g,b,a),
    clear:m=>gl.clear(m),viewport:(x,y,w,h)=>gl.viewport(x,y,w,h),
    enable:t=>gl.enable(t),disable:t=>gl.disable(t),
    offset:(f,u)=>gl.polygonOffset(f,u),
    depthMask:b=>gl.depthMask(!!b),depthFunc:t=>gl.depthFunc(t),cullFace:t=>gl.cullFace(t),
    draw:(n,k,offset)=>gl.drawElementsInstanced(gl.TRIANGLES,n,gl.UNSIGNED_INT,offset,k),
    triangle:()=>gl.drawArrays(gl.TRIANGLES,0,3)
  }}}
}
