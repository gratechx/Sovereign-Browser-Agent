
import React, { useState } from 'react'
export default function InputBar({ onSend }: { onSend: (text: string) => void }) {
  const [text, setText] = useState('')
  return (
    <div className="inputbar">
      <input className="input" placeholder="اكتب أمرك هنا... مثل: open github.com" value={text} onChange={e => setText(e.target.value)} onKeyDown={e => { if (e.key === 'Enter') { onSend(text); setText('') } }} />
    </div>
  )
}
