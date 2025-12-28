
import React from 'react'
export default function MessageList({ messages }: { messages: { role: string, content: string }[] }) {
  return (
    <div>
      {messages.map((m, i) => (
        <div key={i} className="message">{m.role}: {m.content}</div>
      ))}
    </div>
  )
}
