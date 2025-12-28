
import React from 'react'
export default function ReasoningLog({ logs }: { logs: string[] }) {
  if (!logs || logs.length === 0) return null
  return (
    <div className="reasoning">
      <details open>
        <summary>Reasoning Log</summary>
        <ul>
          {logs.map((l, i) => <li key={i}>{l}</li>)}
        </ul>
      </details>
    </div>
  )
}
