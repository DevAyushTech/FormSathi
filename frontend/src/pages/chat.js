import { SVMCM_SOURCE_CONTEXT } from '../knowledge/svmcm.js'

const API_BASE = '' // Same-origin /api requests are proxied by Vercel (and Vite in development).

const conversation = []
let chatSessionId = null
let documentContext = ''
const STORAGE_KEY = 'formsathi-chat-state-v1'
const SESSIONS_KEY = 'formsathi-anonymous-sessions-v1'
function readSessions(){try{const rows=JSON.parse(localStorage.getItem(SESSIONS_KEY)||'[]');return Array.isArray(rows)?rows:[]}catch{return []}}
function persistChat(){
  try {
    const snapshot={id:chatSessionId,conversation:[...conversation],documentContext,updatedAt:new Date().toISOString(),title:(conversation.find(m=>m.role==='user')?.content||'New conversation').slice(0,64)}
    localStorage.setItem(STORAGE_KEY,JSON.stringify({conversation,chatSessionId,documentContext}))
    if(chatSessionId&&(conversation.length||documentContext)){
      const sessions=readSessions().filter(s=>s.id!==chatSessionId)
      sessions.unshift(snapshot)
      localStorage.setItem(SESSIONS_KEY,JSON.stringify(sessions.slice(0,30)))
    }
  } catch {}
}
function restoreChat(){
  try {
    const s=JSON.parse(localStorage.getItem(STORAGE_KEY)||'{}')
    if(Array.isArray(s.conversation))conversation.splice(0,conversation.length,...s.conversation)
    chatSessionId=s.chatSessionId||null;documentContext=s.documentContext||''
  } catch {}
}
function requestKnowledgeContext() {
  const transcript = conversation.slice(-20).map(message => message.content).join(' ')
  const combined = (transcript + ' ' + documentContext).toLowerCase()
  const relevant = /\\bsvmcm\\b|swami vivekananda|merit.?cum.?means/.test(combined)
  return relevant ? SVMCM_SOURCE_CONTEXT : ''
}

function requestDocumentCompatibilityContext() {
  const knowledge = requestKnowledgeContext()
  if (!knowledge) return documentContext
  const remaining = Math.max(0, 16000 - knowledge.length - 2)
  return [knowledge, documentContext.slice(0, remaining)].filter(Boolean).join('\n\n')
}


async function api(path, options = {}) {
  const response = await fetch(API_BASE + path, options)
  const data = await response.json().catch(() => ({}))
  if (!response.ok) throw new Error(data.detail || data.message || `Request failed (${response.status})`)
  return data
}

function renderAssistant(thread, text, sources = []) {
  const wrap = document.createElement('div')
  wrap.className = 'chat-unavailable-message'
  const mark = document.createElement('div')
  mark.className = 'assistant-mark formsathi-logo'
  mark.setAttribute('role','img')
  mark.setAttribute('aria-label','FormSathi logo')
  const content = document.createElement('div')
  const title = document.createElement('strong')
  title.textContent = 'FormSathi'
  const body = document.createElement('p')
  body.textContent = text
  content.append(title, body)
  if (sources.length) {
    const list=document.createElement('div');list.className='chat-source-list'
    const label=document.createElement('small');label.textContent='Sources used';list.append(label)
    sources.forEach(source=>{
      if(!source.official_url||!source.official_url.startsWith('https://'))return
      const item=document.createElement('div');item.className='chat-source-item'
      const a=document.createElement('a');a.href=source.official_url;a.target='_blank';a.rel='noopener noreferrer';a.textContent=source.title;a.title=source.description||source.title
      const meta=document.createElement('small')
      meta.textContent=(source.is_official?'Official government':'Institutional')+(source.page_accessed===true?' page':source.page_accessed===false?' search snippet':' portal directory')+(source.retrieved_at?' · Retrieved '+source.retrieved_at.slice(0,10):'')
      item.append(a,meta);list.append(item)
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
        <a class="chat-brand" href="/" aria-label="FormSathi home"><span class="formsathi-logo" aria-hidden="true"></span><span>FormSathi</span></a>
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
            <div class="welcome-symbol formsathi-logo" role="img" aria-label="FormSathi logo"></div>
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
          <div class="chat-connection-note"><span class="note-dot"></span> AI-powered assistance · verify important information with official sources</div>
          <form class="chat-composer" id="chat-form">
            <label class="composer-attach" title="Upload a PDF or image" aria-label="Upload a PDF or image">＋ <span class="attach-label-text">Upload PDF</span><input type="file" id="chat-file" class="chat-file-input" accept=".pdf,.png,.jpg,.jpeg"></label>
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
  const historyBox=document.getElementById('chat-history')
  const renderHistory=()=>{
    historyBox.innerHTML=''
    const sessions=readSessions()
    if(!sessions.length){historyBox.innerHTML='<div class="history-empty">Your conversations will appear here.</div>';return}
    sessions.forEach(session=>{
      const row=document.createElement('div');row.className='history-row'
      const open=document.createElement('button');open.className='sidebar-item history-chat';open.textContent=session.title||'Saved conversation';open.title=session.title||'Saved conversation'
      open.onclick=()=>{
        conversation.splice(0,conversation.length,...(session.conversation||[]))
        chatSessionId=session.id;documentContext=session.documentContext||''
        persistChat();render({restore:false})
      }
      const del=document.createElement('button');del.className='history-delete';del.title='Delete conversation';del.textContent='×'
      del.onclick=event=>{
        event.stopPropagation()
        if(!confirm('Delete this conversation from this browser?'))return
        localStorage.setItem(SESSIONS_KEY,JSON.stringify(readSessions().filter(item=>item.id!==session.id)))
        if(chatSessionId===session.id){conversation.length=0;chatSessionId=null;documentContext='';localStorage.removeItem(STORAGE_KEY);render({restore:false})}
        else renderHistory()
      }
      row.append(open,del);historyBox.append(row)
    })
  }
  renderHistory()
  if(conversation.length){document.getElementById('chat-welcome')?.remove();conversation.forEach(m=>m.role==='user'?renderUser(thread,m.content):renderAssistant(thread,m.content));thread.scrollTop=thread.scrollHeight}

  const send = async (text) => {
    if (!text.trim() || form.getAttribute('aria-busy') === 'true') return
    if(voiceActive){voiceWaitingForReply=true;try{recognition?.stop()}catch{};setVoiceStatus('Thinking…')}
    document.getElementById('chat-welcome')?.remove()
    chatSessionId ||= crypto.randomUUID()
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
      const result=await api('/api/v1/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({messages:conversation.slice(-20),session_id:chatSessionId,document_context:requestDocumentCompatibilityContext(),knowledge_context:requestKnowledgeContext()})})
      pending.remove()
      if(result.session_id)chatSessionId=result.session_id
      renderAssistant(thread,result.reply,result.sources||[])
      if(voiceActive) speak(result.reply)
      conversation.push({role:'assistant',content:result.reply})
      persistChat();renderHistory()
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
  let restartTimer=null
  let recognitionStarting=false
  const voiceButton=document.getElementById('voice-btn')
  const voiceLanguage=document.getElementById('voice-language')
  const voiceStatus=document.createElement('span')
  voiceStatus.id='voice-status';voiceStatus.className='voice-status';voiceStatus.setAttribute('aria-live','polite')
  voiceButton.before(voiceStatus)
  voiceLanguage.value=localStorage.getItem('formsathi-voice-language')||'en-IN'
  const SpeechRecognition=window.SpeechRecognition||window.webkitSpeechRecognition
  const setVoiceStatus=(value)=>{voiceStatus.textContent=value}
  const scheduleListening=(delay=350)=>{
    clearTimeout(restartTimer)
    if(voiceActive&&!voiceWaitingForReply)restartTimer=setTimeout(startListening,delay)
  }
  function startListening(){
    if(!voiceActive||voiceWaitingForReply||recognitionStarting||!SpeechRecognition)return
    recognitionStarting=true
    const current=new SpeechRecognition()
    recognition=current
    current.lang=voiceLanguage.value
    current.interimResults=true
    current.continuous=false
    current.maxAlternatives=1
    current.onstart=()=>{recognitionStarting=false;setVoiceStatus('Listening…')}
    current.onresult=event=>{
      let finalText=''
      let interimText=''
      for(let i=event.resultIndex;i<event.results.length;i++){
        const part=event.results[i][0]?.transcript||''
        if(event.results[i].isFinal)finalText+=part
        else interimText+=part
      }
      if(interimText)setVoiceStatus('Hearing: '+interimText.slice(0,70))
      if(finalText.trim()){
        voiceWaitingForReply=true
        setVoiceStatus('Thinking…')
        try{current.stop()}catch{}
        input.value=finalText.trim()
        send(finalText.trim())
      }
    }
    current.onerror=event=>{
      recognitionStarting=false
      if(event.error==='aborted')return
      if(event.error==='no-speech'){setVoiceStatus('No speech detected · listening again…');scheduleListening(700);return}
      if(event.error==='not-allowed'||event.error==='service-not-allowed'){
        voiceActive=false;voiceWaitingForReply=false;voiceButton.textContent='🎙';voiceButton.classList.remove('voice-active')
        setVoiceStatus('Microphone permission denied. Allow microphone access and try again.');return
      }
      if(event.error==='audio-capture'){
        setVoiceStatus('No microphone detected. Check your microphone and try again.');scheduleListening(1500);return
      }
      setVoiceStatus('Voice recognition interrupted · reconnecting…')
      scheduleListening(900)
    }
    current.onend=()=>{
      recognitionStarting=false
      if(voiceActive&&!voiceWaitingForReply)scheduleListening(300)
    }
    try{current.start()}
    catch(error){
      recognitionStarting=false
      setVoiceStatus(error.name==='InvalidStateError'?'Restarting microphone…':'Could not start microphone · retrying…')
      scheduleListening(900)
    }
  }
  voiceLanguage.addEventListener('change',()=>{
    localStorage.setItem('formsathi-voice-language',voiceLanguage.value)
    if(voiceActive){
      voiceWaitingForReply=false
      window.speechSynthesis?.cancel()
      try{recognition?.stop()}catch{}
      setVoiceStatus('Switching language…')
      scheduleListening(650)
    }
  })
  function speak(text){
    if(!('speechSynthesis' in window)){
      setVoiceStatus('Speech playback is unavailable in this browser.')
      voiceWaitingForReply=false;scheduleListening();return
    }
    voiceWaitingForReply=true
    setVoiceStatus('Speaking…')
    window.speechSynthesis.cancel()
    const utter=new SpeechSynthesisUtterance(text)
    utter.lang=voiceLanguage.value
    const chooseVoice=()=>{
      const voices=window.speechSynthesis.getVoices()
      const language=voiceLanguage.value.toLowerCase()
      const preferred=voices.find(v=>v.lang.toLowerCase()===language)||voices.find(v=>v.lang.toLowerCase().startsWith(language.slice(0,2)))
      if(preferred)utter.voice=preferred
    }
    chooseVoice()
    utter.onend=()=>{voiceWaitingForReply=false;if(voiceActive){setVoiceStatus('Listening…');scheduleListening(300)}}
    utter.onerror=()=>{voiceWaitingForReply=false;if(voiceActive){setVoiceStatus('Speech playback interrupted · listening…');scheduleListening(500)}}
    window.speechSynthesis.speak(utter)
  }
  async function startVoice(){
    if(!SpeechRecognition){setVoiceStatus('Voice input is not supported here. Please use Chrome or Edge.');return}
    if(!navigator.mediaDevices?.getUserMedia){setVoiceStatus('Microphone access requires a secure browser connection.');return}
    try{
      setVoiceStatus('Requesting microphone permission…')
      const stream=await navigator.mediaDevices.getUserMedia({audio:true})
      stream.getTracks().forEach(track=>track.stop())
      voiceActive=true;voiceWaitingForReply=false
      voiceButton.textContent='⏹';voiceButton.classList.add('voice-active')
      setVoiceStatus('Starting voice assistant…')
      startListening()
    }catch(error){
      setVoiceStatus(error.name==='NotAllowedError'?'Microphone permission denied. Allow access in browser settings.':'Microphone unavailable. Check your device and try again.')
    }
  }
  voiceButton.addEventListener('click',async()=>{
    if(voiceActive){
      voiceActive=false;voiceWaitingForReply=false;clearTimeout(restartTimer)
      try{recognition?.abort()}catch{}
      window.speechSynthesis?.cancel()
      voiceButton.textContent='🎙';voiceButton.classList.remove('voice-active')
      setVoiceStatus('Voice assistant stopped.')
      return
    }
    await startVoice()
  })
  thread.addEventListener('click',e=>{const btn=e.target.closest('.prompt-card');if(btn){input.value=btn.firstChild.textContent.trim();input.focus({preventScroll:true})}})
  form.addEventListener('submit',e=>{e.preventDefault();const text=input.value.trim();if(!text)return;input.value='';input.style.height='auto';send(text)})
  input.addEventListener('input',()=>{input.style.height='auto';input.style.height=Math.min(input.scrollHeight,150)+'px'})
  document.getElementById('new-chat').addEventListener('click',()=>{persistChat();conversation.length=0;chatSessionId=null;documentContext='';localStorage.removeItem(STORAGE_KEY);render({restore:false})})
  document.getElementById('chat-file').addEventListener('change',async e=>{
    const file=e.target.files?.[0];if(!file)return
    chatSessionId ||= crypto.randomUUID()
    const notice=document.createElement('div');notice.className='file-selected';notice.textContent='Uploading '+file.name+'…';composer.prepend(notice)
    const fd=new FormData();fd.append('file',file)
    try{
      const uploaded=await api('/api/v1/documents/upload',{method:'POST',body:fd})
      notice.textContent='Extracted '+uploaded.page_count+' page(s). Running AI analysis…'
      let analysis=await api(`/api/v1/documents/${uploaded.document_id}/analyze?background=true`,{method:'POST'})
      // Analysis now runs server-side after the HTTP response. Poll its persisted
      // status so large documents/provider delays cannot trigger a proxy 502.
      const startedAt=Date.now()
      while(analysis.status==='processing'){
        if(Date.now()-startedAt>10*60*1000)throw new Error('Analysis is taking longer than 10 minutes. Your document is saved; please check again shortly.')
        await new Promise(resolve=>setTimeout(resolve,2000))
        analysis=await api(`/api/v1/documents/${uploaded.document_id}/analysis`)
        notice.textContent=`Analyzing ${file.name}… ${analysis.completed_chunks||0}/${analysis.total_chunks||0} chunks completed`
      }
      if(analysis.status==='failed')throw new Error(analysis.error||'AI analysis failed.')
      if(!analysis.result)throw new Error('The document was processed but the AI returned no structured findings.')
      const source=await api(`/api/v1/documents/${uploaded.document_id}/content`)
      const extracted=(source.pages||[]).map(page=>`[Page ${page.page_number}]\n${page.extracted_text||''}`).join('\n\n')
      const findings=JSON.stringify(analysis.result,null,2)
      documentContext=`DOCUMENT: ${file.name}\nDocument ID: ${uploaded.document_id}\nAnalysis status: ${analysis.status}\n\nFULL EXTRACTED DOCUMENT TEXT:\n${extracted}\n\nSTRUCTURED AI ANALYSIS (first 4,500 characters):\n${findings.slice(0,4500)}`.slice(0,15900)
      const uploadUser=`I uploaded ${file.name}. Please use its extracted text and analysis for my follow-up questions.`
      const uploadAssistant=`**Document analyzed successfully**\n\nFile: ${file.name}\nPages extracted: ${uploaded.page_count}\nAnalysis status: ${analysis.status}\n\n**Key findings**\n${findings.slice(0,3500)}\n\nThe complete extracted text and structured analysis are attached to this chat context. You can now ask questions about any part of this document. The analyzed content is attached to this chat.`
      conversation.push({role:'user',content:uploadUser},{role:'assistant',content:uploadAssistant})
      persistChat();renderUser(thread,uploadUser);renderAssistant(thread,uploadAssistant);renderHistory()
      notice.textContent=`Analysis complete · ${file.name} · ${uploaded.page_count} pages · ${analysis.status}`
      thread.scrollTop=thread.scrollHeight
    }catch(error){notice.textContent=`Upload/analysis failed: ${error.message}`}
    e.target.value=''
  })

}
