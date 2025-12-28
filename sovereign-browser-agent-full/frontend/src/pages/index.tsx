
import React, { useEffect, useState } from 'react'
import InputBar from '../components/InputBar'
import MessageList from '../components/MessageList'
import ReasoningLog from '../components/ReasoningLog'
import StatusBar from '../components/StatusBar'

export default function Home() {
  const [messages, setMessages] = useState<{ role: string, content: string }[]>([])
  const [logs, setLogs] = useState<string[]>([])
  const [status, setStatus] = useState({ connection: 'Unknown', memory: 'Warm', task: 'Idle' })

  async function send(text: string) {
    setStatus(s => ({ ...s, task: 'Running' }))
    setMessages(ms => [...ms, { role: 'User', content: text }])
    try {
      const res = await fetch(`${process.env.API_BASE}/command`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ command: text }) })
      const data = await res.json()
      if (data.error) {
        setMessages(ms => [...ms, { role: 'System', content: data.error }])
      } else {
        setMessages(ms => [...ms, { role: 'System', content: 'Success' }])
        setLogs(data.notes || [])
      }
    } catch (e: any) {
      setMessages(ms => [...ms, { role: 'System', content: 'Connection error' }])
    } finally {
      setStatus(s => ({ ...s, task: 'Idle' }))
    }
  }

  useEffect(() => {
    async function ping() {
      try {
        const res = await fetch(`${process.env.API_BASE}/status`)
        await res.json()
        setStatus(s => ({ ...s, connection: 'OK' }))
      } catch (e) {
        setStatus(s => ({ ...s, connection: 'Down' }))
      }
    }
    const t = setInterval(ping, 2000)
    return () => clearInterval(t)
  }, [])

  return (
    <div className="app">
      <div className="left">
        <StatusBar connection={status.connection} memory={status.memory} task={status.task} />
        <MessageList messages={messages} />
        <ReasoningLog logs={logs} />
        <InputBar onSend={send} />
      </div>
      <div className="right">
        {/* Placeholder for live browser preview */}
      </div>
    </div>
  )
}
