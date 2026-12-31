import {clamp} from './walk.js'

// The view follows the pointer: drag right to look right, drag up to look up.
// A positive pitch raises the camera and looks down, so an upward drag lowers it.
export function look(p,dx,dy,mouse,first){
  const gain=mouse ? .0046 : .007
  p.yaw-=dx*gain
  p.pitch=clamp(p.pitch+dy*gain*.72,first?-1.16:-.87,1.03)
}
