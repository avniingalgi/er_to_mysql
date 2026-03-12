import React, { useState } from 'react'

export default function App(){
  const [image, setImage] = useState(null)
  const [preview, setPreview] = useState(null)
  const [erJson, setErJson] = useState(null)
  const [sql, setSql] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const onFile = (e) => {
    const f = e.target.files?.[0]
    if(!f) return
    setImage(f)
    setPreview(URL.createObjectURL(f))
    setErJson(null)
    setSql('')
    setError('')
  }

  const extract = async () => {
    if(!image) return
    setLoading(true); setError('')
    try{
      const fd = new FormData()
      fd.append('file', image)
      const res = await fetch('/api/extract', { method: 'POST', body: fd })
      if(!res.ok) throw new Error((await res.json()).detail || 'Failed to extract')
      const data = await res.json()
      setErJson(data)
      const res2 = await fetch('/api/sql', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(data) })
      const data2 = await res2.json()
      setSql(data2.sql || '')
    }catch(e){
      setError(String(e))
    }finally{
      setLoading(false)
    }
  }

  const downloadSql = async () => {
    if(!erJson) return
    const res = await fetch('/api/download.sql', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(erJson) })
    const blob = await res.blob()
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'er_schema.sql'
    a.click()
    URL.revokeObjectURL(url)
  }

  return (
    <div className="min-h-screen p-6">
      <div className="max-w-5xl mx-auto space-y-6">
        <header className="flex items-center justify-between">
          <h1 className="text-2xl font-bold">ER → MySQL Converter (MVP)</h1>
          <a className="text-sm underline" href="https://tesseract-ocr.github.io/" target="_blank">Requires Tesseract OCR</a>
        </header>

        <div className="grid md:grid-cols-2 gap-6">
          <div className="bg-white rounded-2xl shadow p-4 space-y-3">
            <label className="block text-sm font-medium">Upload ER Diagram (PNG/JPG)</label>
            <input type="file" accept="image/*" onChange={onFile} className="block w-full" />
            {preview && <img src={preview} alt="preview" className="mt-3 rounded-lg border" />}
            <button onClick={extract} disabled={!image || loading}
              className="mt-3 px-4 py-2 rounded-xl shadow bg-black text-white disabled:opacity-50">
              {loading ? 'Processing…' : 'Extract Entities & Generate SQL'}
            </button>
            {error && <p className="text-red-600 text-sm">{error}</p>}
          </div>

          <div className="space-y-6">
            <div className="bg-white rounded-2xl shadow p-4">
              <h2 className="font-semibold mb-2">Extracted JSON</h2>
              <pre className="text-xs overflow-auto max-h-72">{erJson ? JSON.stringify(erJson, null, 2) : '—'}</pre>
            </div>
            <div className="bg-white rounded-2xl shadow p-4">
              <h2 className="font-semibold mb-2">MySQL Schema</h2>
              <pre className="text-xs overflow-auto max-h-72 whitespace-pre-wrap">{sql || '—'}</pre>
              <button onClick={downloadSql} disabled={!erJson}
                className="mt-3 px-4 py-2 rounded-xl shadow bg-emerald-600 text-white disabled:opacity-50">
                Download .sql
              </button>
            </div>
          </div>
        </div>

        <footer className="text-xs text-slate-500">
          Tip: Keep boxes clean, with entity name on first line, attributes on next lines (comma separated).
        </footer>
      </div>
    </div>
  )
}
