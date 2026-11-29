const SUPABASE_URL=(import.meta.env.VITE_SUPABASE_URL||'').replace(/\/$/,'')
const SUPABASE_KEY=import.meta.env.VITE_SUPABASE_ANON_KEY||''
const STORAGE_KEY='formsathi-auth-v1'

export function getSession(){
  try{return JSON.parse(localStorage.getItem(STORAGE_KEY)||'null')}catch{return null}
}
function saveSession(s){
  const now=Math.floor(Date.now()/1000)
  if(s.expires_in&&!s.expires_at)s.expires_at=now+s.expires_in
  localStorage.setItem(STORAGE_KEY,JSON.stringify(s))
}
export function clearSession(){localStorage.removeItem(STORAGE_KEY)}
export async function authRequest(path,body){
  if(!SUPABASE_URL||!SUPABASE_KEY)throw new Error('Sign-in is not configured. Add the Supabase URL and public anon key to Vercel environment variables.')
  const response=await fetch(SUPABASE_URL+'/auth/v1/'+path,{method:'POST',headers:{apikey:SUPABASE_KEY,'Content-Type':'application/json'},body:JSON.stringify(body)})
  const data=await response.json().catch(()=>({}))
  if(!response.ok)throw new Error(data.msg||data.message||data.error_description||'Authentication failed')
  if(data.access_token){saveSession(data);return data}
  return data
}
export async function signIn(email,password){return authRequest('token?grant_type=password',{email,password})}
export async function signUp(email,password,name){return authRequest('signup',{email,password,data:{display_name:name}})}
export async function refreshSession(){
  const s=getSession()
  if(!s?.refresh_token)return s
  if(s.expires_at&&s.expires_at>Date.now()/1000+60)return s
  const refreshed=await authRequest('token?grant_type=refresh_token',{refresh_token:s.refresh_token})
  return refreshed
}
export async function signOut(){
  const s=getSession()
  if(s?.access_token&&SUPABASE_URL&&SUPABASE_KEY)await fetch(SUPABASE_URL+'/auth/v1/logout',{method:'POST',headers:{apikey:SUPABASE_KEY,Authorization:'Bearer '+s.access_token}}).catch(()=>{})
  clearSession()
}
export async function authHeaders(){
  const s=await refreshSession()
  return s?.access_token?{Authorization:'Bearer '+s.access_token}:{}
}
export function isAuthConfigured(){return Boolean(SUPABASE_URL&&SUPABASE_KEY)}
