import {inject} from '@vercel/analytics'

// A walk is one document. Leave source attribution to Vercel's initial referrer
// and discard both link parameters and any subsequent in-app navigation.
export function startAnalytics(origin){
  if(origin!=='https://dongguk-world.vercel.app')return
  let sent=false
  inject({
    mode:'production',
    beforeSend(event){
      if(sent||event.type!=='pageview')return null
      sent=true
      return {...event,url:origin+'/'}
    }
  })
}
