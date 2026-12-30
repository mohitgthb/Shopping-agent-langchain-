import React, {useState, useEffect, useRef} from 'react'
import {createRoot} from 'react-dom/client'
import Markdown from 'react-markdown'
import {ShoppingBasket, History, Plus, ArrowUp, ArrowUpRight, Leaf, Star, Tags, X, Sparkles} from 'lucide-react'
import '@fontsource/dm-sans/latin-400.css'
import '@fontsource/dm-sans/latin-600.css'
import './style.css'

const ideas = [
  [Leaf,'Organic picks','Find organic honey under $20'],
  [Star,'Top rated','Which nuts have the best reviews?'],
  [Tags,'Compare prices','Compare olive oil and avocado oil']
]

function Groceries(){
  return <svg width="176" height="132" viewBox="0 0 176 132" aria-hidden="true">
    <ellipse cx="88" cy="121" rx="52" ry="5" fill="#ebeadd"/>
    <g stroke="#203e31" strokeWidth="3" strokeLinejoin="round" strokeLinecap="round">
      <path fill="#78b668" d="M85 68Q41 64 42 44Q26 27 45 25Q53 6 65 25Q82 20 77 44Z"/>
      <path d="M55 33L79 65M55 46L65 47" fill="none"/>
      <g transform="rotate(27 112 46)">
        <rect x="100" y="6" width="25" height="88" rx="13" fill="#ffbd62"/>
        <path d="M101 23l10 4m-10 9 10 4m-10 9 10 4" stroke="#ac6226"/>
      </g>
      <path d="M86 43q-2-14-12-16" fill="none"/>
      <path d="M86 36q1-15 15-14-2 13-15 14" fill="#609948"/>
      <circle cx="84" cy="57" r="18" fill="#fc7959"/>
      <path d="M40 66h96l-10 44q-2 9-11 9H61q-9 0-11-9Z" fill="#9dd3a4"/>
      <rect x="35" y="58" width="106" height="14" rx="6" fill="#b6e6b8"/>
      <path d="M64 65L45 46m67 19 19-19" strokeWidth="7"/>
      <path d="M71 87v4m34-4v4" strokeWidth="5"/>
      <path d="M81 96q7 10 14 0" fill="none"/>
      <path d="M62 97h6m40 0h6" stroke="#ef8763" strokeWidth="5"/>
    </g>
    <path fill="#efa42f" d="M19 49q1 11 10 12-9 1-10 12-1-11-10-12 9-1 10-12M149 15q1 10 9 11-8 1-9 11-1-10-9-11 8-1 9-11"/>
    <path fill="#498660" d="M153 80q1 7 7 8-6 1-7 8-1-7-7-8 6-1 7-8"/>
  </svg>
}

function App(){
  const [chats,setChats] = useState(()=>{
    try{return JSON.parse(localStorage.getItem('pantry')) || []}catch{return []}
  })
  const [id,select] = useState(null)
  const [draft,edit] = useState('')
  const [busy,loading] = useState(false)
  const [error,fail] = useState('')
  const dialog = useRef(), feed = useRef(), input = useRef()
  const messages = chats.find(c=>c.id===id)?.messages || []
  useEffect(()=>{
    if(feed.current) feed.current.scrollTop=feed.current.scrollHeight
  },[chats,id,busy])
  function openChat(key){
    select(key)
    edit('')
    fail('')
    dialog.current.close()
    input.current.focus()
  }
  async function send(value){
    const content=value.trim()
    if(!content || busy)return
    const key=id ?? Date.now()
    const next=[...messages,{role:'user',content}]
    function update(items){
      const list=[{id:key,messages:items},...chats.filter(c=>c.id!==key)].slice(0,20)
      setChats(list)
      return list
    }
    select(key)
    update(next)
    loading(true)
    edit('')
    fail('')
    try{
      const res=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(next.slice(-11))})
      const data=await res.json()
      if(!res.ok){fail(data.error); throw Error()}
      const list=update([...next,{role:'assistant',content:data.answer}])
      try{localStorage.setItem('pantry',JSON.stringify(list))}catch{fail('Chat history could not be saved on this device.')}
    }catch{
      setChats(chats)
      edit(content)
      fail(e=>e || 'Could not reach the assistant. Check that server.py is running and retry.')
    }finally{loading(false)}
  }
  return <>
    <header><strong><ShoppingBasket size={31}/>Pantry</strong>
      <button disabled={busy} onClick={()=>dialog.current.showModal()} aria-label="Chat history"><History/><span>History</span></button>
      <button disabled={busy} onClick={()=>openChat(null)}><Plus/>New chat</button>
    </header>
    <main>
      {!messages.length ? <section><Groceries/>
        <h1>What’s on your <em>list?</em></h1>
        <p>Find groceries, compare prices, and check reviews.</p>
      </section> : <article ref={feed} aria-live="polite">
        {messages.map((m,i)=>m.role==='user'? <div className="user" key={i}>{m.content}</div> :
          <div key={i}><b><ShoppingBasket/>Pantry</b><Markdown skipHtml disallowedElements={['img']}>{m.content}</Markdown></div>)}
        {busy && <b><Sparkles/>Checking the store…</b>}
      </article>}
      {error && <p role="alert">{error}</p>}
      <form onSubmit={e=>{e.preventDefault();send(draft)}}>
        <textarea ref={input} aria-label="Shopping request" maxLength={3000} rows="2" placeholder="Ask me to find a product…" value={draft} onChange={e=>edit(e.target.value)} readOnly={busy}
          onKeyDown={e=>{if(e.key==='Enter'&&!e.shiftKey&&!e.nativeEvent.isComposing){e.preventDefault();send(draft)}}}/>
        <button aria-label="Send message" disabled={busy||!draft.trim()}><ArrowUp size={24}/></button>
      </form>
      {!messages.length && <aside>{ideas.map(([Icon,title,text])=>
        <button key={title} onClick={()=>send(text)}><b><Icon/>{title}<ArrowUpRight/></b>{text}</button>)}</aside>}
    </main>
    <footer>Checkout is simulated. No real orders are placed.</footer>
    <dialog ref={dialog}><b>Chat history<button aria-label="Close" onClick={()=>dialog.current.close()}><X/></button></b>
      <p>{chats.length?'Recent chats saved on this device':'No saved chats yet.'}</p>
      {chats.map(c=><button key={c.id} onClick={()=>openChat(c.id)}>{c.messages[0].content}</button>)}
    </dialog>
  </>
}
createRoot(document.getElementById('root')).render(<App/>)
