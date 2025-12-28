
import React from 'react'
export default function StatusBar({ connection, memory, task }: { connection: string, memory: string, task: string }) {
  return (
    <div className="statusbar">
      <div className="indicator">🔌 Connection: {connection}</div>
      <div className="indicator">🧠 Memory: {memory}</div>
      <div className="indicator">🎯 Task: {task}</div>
    </div>
  )
}
