const API_BASE = (import.meta.env.VITE_API_BASE_URL || 'https://formsathi-api.onrender.com').replace(/\/$/, '')
import { getSession, signIn, signUp, signOut, authHeaders, refreshSession } from '../auth.js'

const conversation = []
let chatSessionId = null
let documentContext = ''
const STORAGE_KEY = 'formsathi-chat-state-v1'
function persistChat(){try{localStorage.setItem(STORAGE_KEY,JSON.stringify({conversation,chatSessionId,documentContext}))}catch{}}
function restoreChat(){try{const s=JSON.parse(localStorage.getItem(STORAGE_KEY)||'{}');if(Array.isArray(s.conversation)){conversation.splice(0,conversation.length,...s.conversation)}chatSessionId=s.chatSessionId||null;documentContext=s.documentContext||''}catch{}}

async function api(path, options = {}) {
  const response = await fetch(API_BASE + path, { ...options, headers: { ...(options.headers || {}), ...(options.auth ? await authHeaders() : {}) } })
  const data = await response.json().catch(() => ({}))
  if (!response.ok) throw new Error(data.detail || data.message || `Request failed (${response.status})`)
  return data
}

function renderAssistant(thread, text, sources = []) {
  const wrap = document.createElement('div')
  wrap.className = 'chat-unavailable-message'
  const mark = document.createElement('div')
  mark.className = 'assistant-mark'
  mark.textContent = 'F'
  const content = document.createElement('div')
  const title = document.createElement('strong')
  title.textContent = 'FormSathi'
  const body = document.createElement('p')
  body.textContent = text
  content.append(title, body)
  if (sources.length) {
    const list=document.createElement('div');list.className='chat-source-list'
    const label=document.createElement('small');label.textContent='Official sources';list.append(label)
    sources.forEach(source=>{
      if(!source.official_url||!source.official_url.startsWith('https://'))return
      const a=document.createElement('a');a.href=source.official_url;a.target='_blank';a.rel='noopener noreferrer';a.textContent=source.title;a.title=source.description||source.title
      list.append(a)
    })
    content.append(list)
  }
  wrap.append(mark, content)
  thread.appendChild(wrap)
}

function renderUser(thread, text) {
  const bubble = document.createElement('div')
  bubble.className = 'chat-user-message'
  bubble.textContent = text
  thread.appendChild(bubble)
}

function setBusy(form, input, busy) {
  form.querySelector('.composer-send').disabled = busy
  input.disabled = busy
  form.setAttribute('aria-busy', String(busy))
}

export async function render({restore = true} = {}) {
  if (restore) restoreChat()
  const main = document.getElementById('main')
  main.innerHTML = `
    <div class="chatgpt-shell">
      <aside class="chat-sidebar">
        <a class="chat-brand" href="/" aria-label="FormSathi home"><span class="brand-mark">F</span><span>FormSathi</span></a>
        <button class="new-chat-btn" id="new-chat"><span>＋</span> New chat</button>
        <div class="sidebar-item history-heading">◷ <span>Recent chats</span></div>
        <div id="chat-history" class="chat-history-list"><div class="history-loading">Loading chats…</div></div>
        <div class="sidebar-label">YOUR GUIDE</div>
        <a class="sidebar-item active" href="/chat">⌕ <span>Scheme discovery</span></a>
        <a class="sidebar-item" href="/how-it-works">▤ <span>How it works</span></a>
        <a class="sidebar-item" href="/benefits">◈ <span>Benefits & services</span></a>
        <a class="sidebar-item" href="/safety">◇ <span>Safety & trust</span></a>
        <div class="sidebar-bottom"><div class="sidebar-note">Guidance is informational. Verify requirements with official sources.</div><a href="/privacy">Privacy</a></div>
      </aside>
      <section class="chat-main">
        <header class="chat-top"><div class="chat-top-title">FormSathi <span>▾</span></div><a href="/" class="chat-top-link">Back to website</a></header>
        <div class="chat-thread" id="chat-thread">
          <div class="chat-welcome" id="chat-welcome">
            <div class="welcome-symbol">F</div>
            <h1>What can I help you<br>understand today?</h1>
            <p>Ask about government schemes, eligibility, documents, or application steps.</p>
            <div class="prompt-grid">
              <button class="prompt-card">I am a student. What scholarships can I explore?<span>↗</span></button>
              <button class="prompt-card">Help me understand eligibility requirements.<span>↗</span></button>
              <button class="prompt-card">What documents are usually required?<span>↗</span></button>
              <button class="prompt-card">I need support for my family. Where do I start?<span>↗</span></button>
            </div>
          </div>
        </div>
        <div class="chat-composer-wrap">
          <div id="auth-inline" class="file-selected"></div>
          <div class="chat-connection-note"><span class="note-dot"></span> AI-powered assistance · verify important information with official sources</div>
          <form class="chat-composer" id="chat-form">
            <button type="button" class="composer-attach" id="attach-btn" title="Attach a document">＋</button>
            <input type="file" id="chat-file" hidden accept=".pdf,.png,.jpg,.jpeg">
            <textarea id="chat-input" rows="1" placeholder="Ask FormSathi anything..." aria-label="Message FormSathi"></textarea>
            <select class="voice-language" id="voice-language" aria-label="Voice language" title="Choose voice language"><option value="en-IN">English</option><option value="hi-IN">हिन्दी</option><option value="bn-IN">বাংলা</option><option value="ta-IN">தமிழ்</option><option value="te-IN">తెలుగు</option><option value="mr-IN">मराठी</option><option value="gu-IN">ગુજરાતી</option><option value="kn-IN">ಕನ್ನಡ</option><option value="ml-IN">മലയാളം</option><option value="pa-IN">ਪੰਜਾਬੀ</option></select><button type="button" class="composer-voice" id="voice-btn" title="Start voice conversation">🎙</button>
            <button class="composer-send" type="submit" aria-label="Send message">↑</button>
          </form>
          <div class="composer-footer">FormSathi provides guidance—not official eligibility or approval.</div>
        </div>
      </section>
    </div>
  `
  const thread = document.getElementById('chat-thread')
  const input = document.getElementById('chat-input')
  const form = document.getElementById('chat-form')
  const composer = document.querySelector('.chat-composer-wrap')
  const authBox = document.getElementById('auth-inline')
  const showAuth = () => {
    const session=getSession()
    if(session?.access_token){authBox.textContent='Signed in · '+(session.user?.email||'Account');const out=document.createElement('button');out.textContent='Sign out';out.onclick=async()=>{await signOut();conversation.length=0;chatSessionId=null;documentContext='';localStorage.removeItem(STORAGE_KEY);showAuth();loadHistory()};authBox.append(' ',out);return}
    authBox.innerHTML='Documents require sign-in. <button id=\"auth-open\">Sign in / Create account</button>'
    authBox.querySelector('#auth-open').onclick=()=>{authBox.innerHTML='<form id=\"auth-form\"><input name=\"email\" type=\"email\" required placeholder=\"Email\"><input name=\"password\" type=\"password\" required minlength=\"6\" placeholder=\"Password\"><input name=\"name\" placeholder=\"Name (for signup)\"><button type=\"submit\">Sign in</button><button type=\"button\" id=\"signup\">Create account</button><button type=\"button\" id=\"auth-cancel\">Cancel</button><span id=\"auth-error\"></span></form>';const form=authBox.querySelector('#auth-form');form.onsubmit=async ev=>{ev.preventDefault();try{await signIn(form.email.value,form.password.value);showAuth();loadHistory()}catch(err){authBox.querySelector('#auth-error').textContent=err.message}};authBox.querySelector('#signup').onclick=async()=>{try{const d=await signUp(form.email.value,form.password.value,form.name.value);if(!d.access_token)authBox.querySelector('#auth-error').textContent='Check your email to confirm your account, then sign in.';else {showAuth();loadHistory()}}catch(err){authBox.querySelector('#auth-error').textContent=err.message}};authBox.querySelector('#auth-cancel').onclick=showAuth}
  }
  showAuth()
  const historyBox=document.getElementById('chat-history')
  let historyRequest=0
  const loadHistory=async()=>{
    const requestId=++historyRequest
    historyBox.innerHTML='<div class="history-loading">Loading chats…</div>'
    let session
    try { session=await refreshSession() }
    catch(error) {
      historyBox.innerHTML=''
      const message=document.createElement('div');message.className='history-empty'
      message.textContent='Your sign-in session expired. Please sign in again to load saved chats.'
      historyBox.append(message);return
    }
    if(!session?.access_token) {
      historyBox.innerHTML='<div class="history-empty">Sign in to load saved chats.</div>'
      return
    }
    try {
      const data=await api('/api/v1/chat/sessions',{auth:true})
      if(requestId!==historyRequest)return
      historyBox.innerHTML=''
      const sessions=Array.isArray(data.sessions)?data.sessions:[]
      if(!sessions.length){historyBox.innerHTML='<div class="history-empty">No saved chats yet.</div>';return}
      sessions.forEach(s=>{
        const row=document.createElement('div');row.className='history-row'
        const b=document.createElement('button');b.className='sidebar-item history-chat';b.title=s.title||'Saved conversation';b.textContent=s.title||'Saved conversation'
        b.onclick=async()=>{
          b.disabled=true
          try {
            const d=await api('/api/v1/chat/sessions/'+encodeURIComponent(s.id),{auth:true})
            const msgs=Array.isArray(d.messages)?d.messages:[]
            conversation.splice(0,conversation.length,...msgs.filter(m=>!m.content?.startsWith('[FORMSATHI_DOCUMENT_CONTEXT]')).map(m=>({role:m.role,content:m.content})))
            chatSessionId=s.id
            documentContext=d.document_context||msgs.filter(m=>m.content?.startsWith('[FORMSATHI_DOCUMENT_CONTEXT]')).map(m=>m.content.replace('[FORMSATHI_DOCUMENT_CONTEXT]','')).join('\\n\\n')
            persistChat();render({restore:false})
          } catch(err) {
            const message=document.createElement('div');message.className='history-empty';message.textContent='Could not load conversation: '+(err.message||'Unknown error')
            historyBox.prepend(message)
          } finally { b.disabled=false }
        }
        const del=document.createElement('button');del.className='history-delete';del.title='Delete conversation';del.textContent='×'
        del.onclick=async ev=>{
          ev.stopPropagation()
          if(!confirm('Delete this conversation permanently?'))return
          row.remove()
          try {
            await api('/api/v1/chat/sessions/'+encodeURIComponent(s.id),{method:'DELETE',auth:true})
            if(chatSessionId===s.id){conversation.length=0;chatSessionId=null;documentContext='';localStorage.removeItem(STORAGE_KEY);render({restore:false})}
          } catch(err) {
            historyBox.prepend(row)
            const message=document.createElement('div');message.className='history-empty';message.textContent='Could not delete chat: '+(err.message||'Unknown error');historyBox.prepend(message)
          }
        }
        row.append(b,del);historyBox.append(row)
      })
    } catch(error) {
      if(requestId!==historyRequest)return
      historyBox.innerHTML=''
      const message=document.createElement('div');message.className='history-empty'
      message.textContent='Could not load chats: '+(error.message||'Unknown error')
      historyBox.append(message)
    }
  }
  loadHistory()
  if(conversation.length){document.getElementById('chat-welcome')?.remove();conversation.forEach(m=>m.role==='user'?renderUser(thread,m.content):renderAssistant(thread,m.content));thread.scrollTop=thread.scrollHeight}

  const send = async (text) => {
    if (!text.trim() || form.getAttribute('aria-busy') === 'true') return
    document.getElementById('chat-welcome')?.remove()
    renderUser(thread, text)
    conversation.push({role:'user',content:text})
    persistChat()
    const pending = document.createElement('div')
    pending.className='chat-unavailable-message'
    pending.textContent='FormSathi is thinking…'
    thread.appendChild(pending)
    thread.scrollTop=thread.scrollHeight
    setBusy(form,input,true)
    try {
      const result=await api('/api/v1/chat',{method:'POST',headers:{'Content-Type':'application/json'},auth:true,body:JSON.stringify({messages:conversation.slice(-10),session_id:chatSessionId,document_context:documentContext})})
      pending.remove()
      chatSessionId=result.session_id||chatSessionId
      renderAssistant(thread,result.reply,result.sources||[])
      if(voiceActive) speak(result.reply)
      conversation.push({role:'assistant',content:result.reply})
      persistChat()
    } catch(error) {
      pending.remove()
      renderAssistant(thread,`I couldn't connect right now. ${error.message}. Please try again in a moment.`)
      conversation.pop()
      persistChat()
      if(voiceActive){voiceWaitingForReply=false;setTimeout(startListening,500)}
    } finally {
      setBusy(form,input,false)
      input.focus({preventScroll:true})
      thread.scrollTop=thread.scrollHeight
    }
  }

  let voiceActive=false
  let voiceWaitingForReply=false
  let recognition=null
  const voiceButton=document.getElementById('voice-btn')
  const voiceLanguage=document.getElementById('voice-language')
  voiceLanguage.value=localStorage.getItem('formsathi-voice-language')||'en-IN'
  voiceLanguage.addEventListener('change',()=>{localStorage.setItem('formsathi-voice-language',voiceLanguage.value);if(voiceActive){recognition?.stop();startListening()}})
  const SpeechRecognition=window.SpeechRecognition||window.webkitSpeechRecognition
  function startListening(){
    if(!voiceActive||voiceWaitingForReply||!SpeechRecognition)return
    recognition=new SpeechRecognition();recognition.lang=voiceLanguage.value;recognition.interimResults=true;recognition.continuous=false
    recognition.onresult=e=>{const result=e.results[e.results.length-1];if(result.isFinal){voiceWaitingForReply=true;input.value=result[0].transcript;send(result[0].transcript)}}
    recognition.onerror=e=>{if(e.error!=='no-speech'&&e.error!=='aborted'){voiceActive=false;voiceButton.textContent='🎙';voiceButton.classList.remove('voice-active');alert('Voice recognition error: '+e.error)}}
    recognition.onend=()=>{if(voiceActive&&!voiceWaitingForReply)setTimeout(startListening,250)}
    try{recognition.start()}catch{}
  }
  function speak(text){
    if(!('speechSynthesis' in window)){voiceWaitingForReply=false;startListening();return}
    window.speechSynthesis.cancel()
    const utter=new SpeechSynthesisUtterance(text);utter.lang=voiceLanguage.value
    const voices=window.speechSynthesis.getVoices()
    const preferred=voices.find(v=>v.lang.toLowerCase()===voiceLanguage.value.toLowerCase())||voices.find(v=>v.lang.toLowerCase().startsWith(voiceLanguage.value.slice(0,2).toLowerCase()))
    if(preferred)utter.voice=preferred
    utter.onend=()=>{voiceWaitingForReply=false;if(voiceActive)startListening()}
    utter.onerror=()=>{voiceWaitingForReply=false;if(voiceActive)startListening()}
    window.speechSynthesis.speak(utter)
  }
  voiceButton.addEventListener('click',()=>{
    if(!SpeechRecognition){alert('Voice recognition is not supported in this browser. Use Chrome or Edge.');return}
    if(voiceActive){voiceActive=false;voiceWaitingForReply=false;recognition?.stop();window.speechSynthesis.cancel();voiceButton.textContent='🎙';voiceButton.classList.remove('voice-active');return}
    voiceActive=true;voiceWaitingForReply=false;voiceButton.textContent='⏹';voiceButton.classList.add('voice-active');startListening()
  })
  thread.addEventListener('click',e=>{const btn=e.target.closest('.prompt-card');if(btn){input.value=btn.firstChild.textContent.trim();input.focus({preventScroll:true})}})
  form.addEventListener('submit',e=>{e.preventDefault();const text=input.value.trim();if(!text)return;input.value='';input.style.height='auto';send(text)})
  input.addEventListener('input',()=>{input.style.height='auto';input.style.height=Math.min(input.scrollHeight,150)+'px'})
  document.getElementById('new-chat').addEventListener('click',()=>{conversation.length=0;chatSessionId=null;documentContext='';localStorage.removeItem(STORAGE_KEY);render({restore:false})})
  document.getElementById('attach-btn').addEventListener('click',()=>document.getElementById('chat-file').click())
  const noticeAuth=()=>{authBox.scrollIntoView({behavior:'smooth',block:'center'});authBox.style.border='1px solid #a87542';authBox.textContent='Please sign in above to upload and analyze a private document.'}
  document.getElementById('chat-file').addEventListener('change',async e=>{
    const file=e.target.files?.[0]; if(!file)return
    if(!getSession()?.access_token){noticeAuth();e.target.value='';return}
    const notice=document.createElement('div');notice.className='file-selected';notice.textContent='Uploading and extracting '+file.name+'…';composer.prepend(notice)
    const fd=new FormData();fd.append('file',file)
    try{
      const uploaded=await api('/api/v1/documents/upload',{method:'POST',body:fd,auth:true})
      notice.textContent=`Uploaded: ${file.name} · ${uploaded.processing_status}. Analyzing document…`
      const analysis=await api(`/api/v1/documents/${uploaded.document_id}/analyze`,{method:'POST',auth:true})
      const result=analysis.result
      const readable=result?JSON.stringify(result,null,2):'The document was processed, but no structured findings were returned.'
      documentContext += `\n\nDocument: ${file.name}\nAnalysis status: ${analysis.status}\nExtracted findings: ${result?JSON.stringify(result):'No structured findings returned.'}`
      documentContext = documentContext.slice(-12000)
      persistChat()
      const uploadUser=`Please review my uploaded document: ${file.name}`
      const uploadAssistant=`Document analysis ${analysis.status}.\n\n${readable}\n\nPlease verify extracted information against the original document and official sources.`
      if(!chatSessionId){const created=await api('/api/v1/chat/sessions',{method:'POST',headers:{'Content-Type':'application/json'},auth:true,body:JSON.stringify({title:file.name})});chatSessionId=created.session_id}
      const persistedContext='[FORMSATHI_DOCUMENT_CONTEXT] Document: '+file.name+'\nAnalysis status: '+analysis.status+'\nFindings: '+(result?JSON.stringify(result):'No structured findings returned.')
      await api('/api/v1/chat/sessions/'+chatSessionId+'/messages',{method:'POST',headers:{'Content-Type':'application/json'},auth:true,body:JSON.stringify({messages:[{role:'user',content:uploadUser},{role:'assistant',content:uploadAssistant},{role:'assistant',content:persistedContext}]})})
      conversation.push({role:'user',content:uploadUser},{role:'assistant',content:uploadAssistant})
      persistChat()
      loadHistory()
      renderUser(thread,uploadUser)
      renderAssistant(thread,uploadAssistant)
      notice.textContent=`Analysis finished: ${analysis.status} · ${file.name}`
      thread.scrollTop=thread.scrollHeight
    }catch(error){notice.textContent=`Upload/analysis failed: ${error.message}`}
    e.target.value=''
  })
}
