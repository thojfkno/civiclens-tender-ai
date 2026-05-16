import { useState, useEffect } from "react"
import axios from "axios"
import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer } from "recharts"

const API = "https://civiclens-tender-ai-production.up.railway.app/api"
const COLORS = { "High Risk": "#E24B4A", "Suspicious": "#EF9F27", "Safe": "#97C459" }

const riskColor = (level) => {
  if (level === "High Risk") return { bg: "#FCEBEB", text: "#791F1F", border: "#F09595" }
  if (level === "Suspicious") return { bg: "#FAEEDA", text: "#633806", border: "#EF9F27" }
  return { bg: "#EAF3DE", text: "#27500A", border: "#97C459" }
}

function UploadPage() {
  const [file, setFile] = useState(null)
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [dragging, setDragging] = useState(false)

  const analyze = async () => {
    if (!file) return
    setLoading(true); setResult(null)
    const form = new FormData()
    form.append("file", file)
    try {
      const res = await axios.post(`${API}/upload/analyze`, form)
      setResult(res.data)
    } catch (e) {
      setResult({ error: e.response?.data?.detail || "Analysis failed" })
    }
    setLoading(false)
  }

  const severityColor = (s) => s === "High" ? "#E24B4A" : s === "Medium" ? "#EF9F27" : "#97C459"

  return (
    <div style={{ maxWidth:"720px", margin:"2rem auto", padding:"0 1rem" }}>
      <div style={{ background:"#fff", borderRadius:"12px", border:"0.5px solid #e0e0e0", padding:"2rem" }}>
        <div style={{ fontSize:"16px", fontWeight:600, marginBottom:"4px" }}>Analyze Tender Document</div>
        <div style={{ fontSize:"13px", color:"#888", marginBottom:"1.5rem" }}>Upload a PDF or TXT tender document to detect anomalies</div>

        <div onDragOver={e => { e.preventDefault(); setDragging(true) }}
          onDragLeave={() => setDragging(false)}
          onDrop={e => { e.preventDefault(); setDragging(false); setFile(e.dataTransfer.files[0]) }}
          style={{ border:`2px dashed ${dragging ? "#1a1a2e" : "#ddd"}`, borderRadius:"10px",
            padding:"2.5rem", textAlign:"center", cursor:"pointer", marginBottom:"1rem",
            background: dragging ? "#f0f4ff" : "#fafafa", transition:"all 0.2s" }}
          onClick={() => document.getElementById("fileInput").click()}>
          <div style={{ fontSize:"32px", marginBottom:"8px" }}>📄</div>
          <div style={{ fontSize:"14px", color:"#555" }}>
            {file ? file.name : "Drop PDF or TXT here, or click to browse"}
          </div>
          {file && <div style={{ fontSize:"12px", color:"#888", marginTop:"4px" }}>{(file.size/1024).toFixed(1)} KB</div>}
          <input id="fileInput" type="file" accept=".pdf,.txt" style={{ display:"none" }}
            onChange={e => setFile(e.target.files[0])} />
        </div>

        <button onClick={analyze} disabled={!file || loading}
          style={{ width:"100%", padding:"10px", background: file ? "#1a1a2e" : "#ccc",
            color:"#fff", border:"none", borderRadius:"8px", fontSize:"14px",
            cursor: file ? "pointer" : "not-allowed", fontWeight:500 }}>
          {loading ? "Analyzing..." : "Analyze Document"}
        </button>
      </div>

      {result && (
        <div style={{ background:"#fff", borderRadius:"12px", border:"0.5px solid #e0e0e0", padding:"2rem", marginTop:"1rem" }}>
          {result.error ? (
            <div style={{ color:"#E24B4A" }}>Error: {result.error}</div>
          ) : (
            <>
              <div style={{ display:"flex", justifyContent:"space-between", alignItems:"center", marginBottom:"1.5rem" }}>
                <div>
                  <div style={{ fontSize:"13px", color:"#888" }}>{result.filename}</div>
                  <div style={{ fontSize:"28px", fontWeight:600, color: result.risk_score >= 0.5 ? "#E24B4A" : result.risk_score >= 0.25 ? "#EF9F27" : "#27500A" }}>
                    Risk Score: {result.risk_score}
                  </div>
                </div>
                <span style={{ ...riskColor(result.risk_level), padding:"6px 18px", borderRadius:"20px", fontSize:"13px", fontWeight:600,
                  background: riskColor(result.risk_level).bg, color: riskColor(result.risk_level).text,
                  border: `1px solid ${riskColor(result.risk_level).border}` }}>
                  {result.risk_level}
                </span>
              </div>

              <div style={{ display:"grid", gridTemplateColumns:"1fr 1fr", gap:"8px", marginBottom:"1.5rem" }}>
                {[
                  { label:"Flags Found", value: result.flags_found, color: result.flags_found > 0 ? "#E24B4A" : "#27500A" },
                  { label:"Word Count", value: result.word_count }
                ].map((s,i) => (
                  <div key={i} style={{ background:"#f8f9fa", borderRadius:"8px", padding:"12px 16px" }}>
                    <div style={{ fontSize:"12px", color:"#888" }}>{s.label}</div>
                    <div style={{ fontSize:"22px", fontWeight:600, color: s.color || "#1a1a2e" }}>{s.value}</div>
                  </div>
                ))}
              </div>

              {result.flags.length > 0 && (
                <>
                  <div style={{ fontSize:"13px", fontWeight:600, marginBottom:"10px" }}>Anomalies Detected</div>
                  {result.flags.map((f, i) => (
                    <div key={i} style={{ display:"flex", justifyContent:"space-between", alignItems:"center",
                      padding:"10px 14px", borderRadius:"8px", border:"0.5px solid #eee", marginBottom:"8px" }}>
                      <div>
                        <div style={{ fontSize:"13px", fontWeight:500 }}>{f.flag}</div>
                        <div style={{ fontSize:"12px", color:"#888" }}>{f.detail}</div>
                      </div>
                      <span style={{ background: severityColor(f.severity)+"20", color: severityColor(f.severity),
                        padding:"2px 10px", borderRadius:"12px", fontSize:"11px", fontWeight:600 }}>
                        {f.severity}
                      </span>
                    </div>
                  ))}
                </>
              )}

              {result.flags.length === 0 && (
                <div style={{ textAlign:"center", padding:"1rem", color:"#27500A", background:"#EAF3DE", borderRadius:"8px" }}>
                  ✓ No anomalies detected in this document
                </div>
              )}

              <div style={{ marginTop:"1.5rem", borderTop:"0.5px solid #eee", paddingTop:"1rem" }}>
                <div style={{ fontSize:"12px", fontWeight:500, color:"#555", marginBottom:"6px" }}>Document Preview</div>
                <div style={{ fontSize:"12px", color:"#666", background:"#f8f9fa", padding:"12px", borderRadius:"8px", lineHeight:"1.6", whiteSpace:"pre-wrap" }}>
                  {result.preview}...
                </div>
              </div>
            </>
          )}
        </div>
      )}
    </div>
  )
}

function AlertsPage() {
  const [alerts, setAlerts] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    axios.get(`${API}/alerts`).then(r => { setAlerts(r.data); setLoading(false) })
      .catch(() => setLoading(false))
  }, [])

  if (loading) return <div style={{textAlign:"center",padding:"3rem",color:"#888"}}>Loading alerts...</div>
  if (!alerts) return <div style={{textAlign:"center",padding:"3rem",color:"#E24B4A"}}>Could not load alerts</div>

  return (
    <div style={{ maxWidth:"860px", margin:"2rem auto", padding:"0 1rem" }}>
      <div style={{ display:"flex", justifyContent:"space-between", alignItems:"center", marginBottom:"1rem" }}>
        <div>
          <div style={{ fontSize:"16px", fontWeight:600 }}>🚨 Active Risk Alerts</div>
          <div style={{ fontSize:"13px", color:"#888" }}>Top flagged tenders requiring immediate review</div>
        </div>
        <div style={{ background:"#FCEBEB", color:"#E24B4A", border:"1px solid #F09595", borderRadius:"20px", padding:"4px 16px", fontSize:"13px", fontWeight:600 }}>
          {alerts.total_alerts} High Risk Tenders
        </div>
      </div>

      {alerts.alerts.map((a, i) => (
        <div key={i} style={{ background:"#fff", borderRadius:"10px", border:`1px solid ${a.severity==="Critical" ? "#F09595" : "#e0e0e0"}`,
          padding:"1rem 1.25rem", marginBottom:"10px", display:"flex", justifyContent:"space-between", alignItems:"center" }}>
          <div style={{ display:"flex", gap:"1rem", alignItems:"center" }}>
            <div style={{ background: a.severity==="Critical" ? "#FCEBEB" : "#FAEEDA", color: a.severity==="Critical" ? "#E24B4A" : "#EF9F27",
              borderRadius:"8px", padding:"8px 12px", fontWeight:700, fontSize:"13px", minWidth:"60px", textAlign:"center" }}>
              {a.anomaly_score}
            </div>
            <div>
              <div style={{ fontWeight:600, fontSize:"14px" }}>{a.tender_id}</div>
              <div style={{ fontSize:"12px", color:"#666" }}>{a.department} · {a.state}</div>
              <div style={{ fontSize:"12px", color:"#888" }}>Est. Value: ₹{a.estimated_value_lakhs} Lakhs</div>
            </div>
          </div>
          <div style={{ display:"flex", gap:"8px", alignItems:"center" }}>
            <span style={{ background: a.severity==="Critical" ? "#FCEBEB" : "#FAEEDA",
              color: a.severity==="Critical" ? "#E24B4A" : "#EF9F27",
              border: `1px solid ${a.severity==="Critical" ? "#F09595" : "#EF9F27"}`,
              padding:"2px 12px", borderRadius:"12px", fontSize:"11px", fontWeight:600 }}>
              {a.severity}
            </span>
            <a href={`${API}/tenders/${a.tender_id}/report`} target="_blank"
              style={{ background:"#1a1a2e", color:"#fff", padding:"4px 12px", borderRadius:"6px", fontSize:"11px", textDecoration:"none" }}>
              ⬇ PDF
            </a>
          </div>
        </div>
      ))}
    </div>
  )
}

export default function App() {
  const [tab, setTab] = useState("dashboard")
  const [stats, setStats] = useState(null)
  const [tenders, setTenders] = useState([])
  const [filter, setFilter] = useState("All")
  const [search, setSearch] = useState("")
  const [selected, setSelected] = useState(null)
  const [explain, setExplain] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([
      axios.get(`${API}/tenders/stats`),
      axios.get(`${API}/tenders/`)
    ]).then(([s, t]) => {
      setStats(s.data); setTenders(t.data.tenders); setLoading(false)
    }).catch(err => { console.error(err); setLoading(false) })
  }, [])

  const fetchExplain = async (id) => {
    setSelected(id); setExplain(null)
    const res = await axios.get(`${API}/tenders/${id}/explain`)
    setExplain(res.data)
  }

  const exportCSV = () => {
    const rows = [["Tender ID","Department","State","Value","Bidders","Score","Risk"]]
    filtered.forEach(t => rows.push([t.tender_id,t.department,t.state,t.estimated_value_lakhs,t.num_bidders,t.anomaly_score,t.risk_level]))
    const blob = new Blob([rows.map(r=>r.join(",")).join("\n")], {type:"text/csv"})
    const a = document.createElement("a"); a.href = URL.createObjectURL(blob)
    a.download = "civiclens_tenders.csv"; a.click()
  }

  const filtered = tenders
    .filter(t => filter === "All" || t.risk_level === filter)
    .filter(t => !search || t.tender_id.includes(search.toUpperCase()) ||
      t.department.toLowerCase().includes(search.toLowerCase()) ||
      t.state.toLowerCase().includes(search.toLowerCase()))

  const chartData = stats ? [
    { name: "High Risk", value: stats.flagged },
    { name: "Suspicious", value: stats.suspicious },
    { name: "Safe", value: stats.safe }
  ] : []

  if (loading) return <div style={{display:"flex",alignItems:"center",justifyContent:"center",height:"100vh",color:"#888"}}>Loading CivicLens...</div>

  return (
    <div style={{ fontFamily:"'Segoe UI',sans-serif", background:"#f8f9fa", minHeight:"100vh" }}>
      <div style={{ background:"#1a1a2e", color:"#fff", padding:"0 2rem", display:"flex", alignItems:"center", gap:"1rem", height:"56px" }}>
        <span style={{ fontSize:"20px", fontWeight:600 }}>CivicLens</span>
        <span style={{ fontSize:"12px", background:"#E24B4A", color:"#fff", padding:"2px 8px", borderRadius:"12px" }}>AI</span>
        <div style={{ display:"flex", gap:"4px", marginLeft:"2rem" }}>
          {["dashboard","upload","alerts"].map(t => (
            <button key={t} onClick={() => setTab(t)}
              style={{ padding:"4px 16px", borderRadius:"20px", border:"none", fontSize:"13px", cursor:"pointer",
                background: tab===t ? "#fff" : "transparent", color: tab===t ? "#1a1a2e" : "#aaa" }}>
              {t === "dashboard" ? "📊 Dashboard" : t === "upload" ? "📄 Analyze Doc" : "🚨 Alerts"}
            </button>
          ))}
        </div>
        <span style={{ fontSize:"13px", color:"#aaa", marginLeft:"auto" }}>Government Tender Anomaly Detector</span>
        {tab === "dashboard" && (
          <button onClick={exportCSV} style={{ background:"#2a2a4e", color:"#fff", border:"1px solid #444", borderRadius:"6px", padding:"4px 14px", fontSize:"12px", cursor:"pointer" }}>
            ⬇ Export CSV
          </button>
        )}
      </div>

     {tab === "upload" ? <UploadPage /> : tab === "alerts" ? <AlertsPage /> : (
        <div style={{ padding:"1.5rem 2rem" }}>
          <div style={{ display:"grid", gridTemplateColumns:"1fr 1fr 1fr 1fr 220px", gap:"12px", marginBottom:"1.5rem" }}>
            {[
              { label:"Total tenders", value: stats?.total },
              { label:"Flagged high risk", value: stats?.flagged, color:"#E24B4A" },
              { label:"Suspicious", value: stats?.suspicious, color:"#EF9F27" },
              { label:"Avg anomaly score", value: stats?.avg_score?.toFixed(3) },
            ].map((c, i) => (
              <div key={i} style={{ background:"#fff", borderRadius:"10px", padding:"1rem 1.25rem", border:"0.5px solid #e0e0e0" }}>
                <div style={{ fontSize:"12px", color:"#888", marginBottom:"6px" }}>{c.label}</div>
                <div style={{ fontSize:"24px", fontWeight:500, color: c.color || "#1a1a2e" }}>{c.value}</div>
              </div>
            ))}
            <div style={{ background:"#fff", borderRadius:"10px", border:"0.5px solid #e0e0e0", padding:"0.5rem" }}>
              <div style={{ fontSize:"11px", color:"#888", textAlign:"center", marginBottom:"2px" }}>Risk Distribution</div>
              <ResponsiveContainer width="100%" height={80}>
                <PieChart>
                  <Pie data={chartData} cx="50%" cy="50%" innerRadius={22} outerRadius={38} dataKey="value">
                    {chartData.map((entry, i) => <Cell key={i} fill={COLORS[entry.name]} />)}
                  </Pie>
                  <Tooltip formatter={(v, n) => [v, n]} />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div style={{ display:"flex", gap:"8px", marginBottom:"1rem", alignItems:"center" }}>
            {["All","Safe","Suspicious","High Risk"].map(f => (
              <button key={f} onClick={() => setFilter(f)}
                style={{ padding:"5px 16px", borderRadius:"20px", border:"0.5px solid #ccc",
                  background: filter===f ? "#1a1a2e" : "#fff", color: filter===f ? "#fff" : "#333",
                  cursor:"pointer", fontSize:"13px" }}>
                {f}
              </button>
            ))}
            <input value={search} onChange={e => setSearch(e.target.value)}
              placeholder="Search by ID, dept, state..."
              style={{ marginLeft:"auto", padding:"5px 12px", borderRadius:"20px", border:"0.5px solid #ccc", fontSize:"13px", width:"220px", outline:"none" }} />
            <span style={{ fontSize:"13px", color:"#888" }}>Showing {filtered.length}</span>
          </div>

          <div style={{ display:"grid", gridTemplateColumns: selected ? "1fr 380px" : "1fr", gap:"16px" }}>
            <div style={{ background:"#fff", borderRadius:"10px", border:"0.5px solid #e0e0e0", overflow:"hidden" }}>
              <table style={{ width:"100%", borderCollapse:"collapse", fontSize:"13px" }}>
                <thead>
                  <tr style={{ background:"#f5f5f5", borderBottom:"0.5px solid #e0e0e0" }}>
                    {["Tender ID","Department","State","Est. Value (L)","Bidders","Risk Score","Risk Level"].map(h => (
                      <th key={h} style={{ padding:"10px 12px", textAlign:"left", fontWeight:500, color:"#555" }}>{h}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {filtered.map((t, i) => {
                    const c = riskColor(t.risk_level)
                    return (
                      <tr key={i} onClick={() => fetchExplain(t.tender_id)}
                        style={{ borderBottom:"0.5px solid #f0f0f0", cursor:"pointer", background: selected===t.tender_id ? "#f0f4ff" : "transparent" }}
                        onMouseEnter={e => e.currentTarget.style.background="#f9f9f9"}
                        onMouseLeave={e => e.currentTarget.style.background= selected===t.tender_id ? "#f0f4ff":"transparent"}>
                        <td style={{ padding:"10px 12px", fontWeight:500 }}>{t.tender_id}</td>
                        <td style={{ padding:"10px 12px", color:"#444" }}>{t.department}</td>
                        <td style={{ padding:"10px 12px", color:"#444" }}>{t.state}</td>
                        <td style={{ padding:"10px 12px" }}>₹{t.estimated_value_lakhs}</td>
                        <td style={{ padding:"10px 12px" }}>{t.num_bidders}</td>
                        <td style={{ padding:"10px 12px", fontWeight:500 }}>{t.anomaly_score}</td>
                        <td style={{ padding:"10px 12px" }}>
                          <span style={{ background:c.bg, color:c.text, border:`0.5px solid ${c.border}`, padding:"2px 10px", borderRadius:"12px", fontSize:"11px", fontWeight:500 }}>
                            {t.risk_level}
                          </span>
                        </td>
                      </tr>
                    )
                  })}
                </tbody>
              </table>
            </div>

            {selected && (
              <div style={{ background:"#fff", borderRadius:"10px", border:"0.5px solid #e0e0e0", padding:"1.25rem" }}>
                <div style={{ display:"flex", justifyContent:"space-between", alignItems:"center", marginBottom:"12px" }}>
                  <span style={{ fontWeight:500, fontSize:"14px" }}>AI Explanation</span>
                  <a href={`${API}/tenders/${selected}/report`} target="_blank"
                    style={{ background:"#1a1a2e", color:"#fff", border:"none", borderRadius:"6px",
                      padding:"4px 10px", fontSize:"11px", cursor:"pointer", textDecoration:"none" }}>
                    ⬇ PDF
                  </a>
                  <button onClick={() => { setSelected(null); setExplain(null) }} style={{ border:"none", background:"none", cursor:"pointer", color:"#888", fontSize:"18px" }}>×</button>
                </div>
                {!explain ? <div style={{ color:"#888", fontSize:"13px" }}>Loading...</div> : (
                  <>
                    <div style={{ fontSize:"12px", color:"#888" }}>{explain.tender_id}</div>
                    <div style={{ fontSize:"22px", fontWeight:600, color: explain.anomaly_score > 0.65 ? "#E24B4A" : "#27500A", marginBottom:"16px" }}>
                      Score: {explain.anomaly_score}
                    </div>
                    <div style={{ fontSize:"13px", fontWeight:500, marginBottom:"8px" }}>Top risk factors</div>
                    {explain.top_reasons?.map((r, i) => (
                      <div key={i} style={{ marginBottom:"10px" }}>
                        <div style={{ display:"flex", justifyContent:"space-between", fontSize:"12px", marginBottom:"3px" }}>
                          <span style={{ color:"#555" }}>{r.feature.replace(/_/g," ")}</span>
                          <span style={{ color: r.direction.includes("increases") ? "#E24B4A" : "#27500A", fontWeight:500 }}>
                            {r.direction.includes("increases") ? "▲ Risk" : "▼ Safe"}
                          </span>
                        </div>
                        <div style={{ background:"#f0f0f0", borderRadius:"4px", height:"6px" }}>
                          <div style={{ width:`${Math.min(Math.abs(r.impact)*200,100)}%`, height:"6px", borderRadius:"4px", background: r.direction.includes("increases") ? "#E24B4A" : "#27500A" }} />
                        </div>
                      </div>
                    ))}
                    <div style={{ borderTop:"0.5px solid #eee", marginTop:"12px", paddingTop:"12px" }}>
                      <div style={{ fontSize:"12px", fontWeight:500, color:"#555", marginBottom:"8px" }}>Raw features</div>
                      {Object.entries(explain.raw_features || {}).map(([k, v]) => (
                        <div key={k} style={{ display:"flex", justifyContent:"space-between", fontSize:"12px", padding:"3px 0", borderBottom:"0.5px solid #f5f5f5" }}>
                          <span style={{ color:"#666" }}>{k.replace(/_/g," ")}</span>
                          <span style={{ fontWeight:500 }}>{typeof v === "number" ? v.toFixed(2) : v}</span>
                        </div>
                      ))}
                    </div>
                  </>
                )}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  )
}