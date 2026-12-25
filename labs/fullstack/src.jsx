import React, { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { formatMetric } from "./metrics.js";
import "./style.css";
function App() {
  const [data,setData]=useState(null), [error,setError]=useState(""), [loading,setLoading]=useState(false);
  async function refresh() {
    setLoading(true); setError("");
    try {
      const responses=await Promise.all([fetch("/api/summary"),fetch("/api/days")]);
      if(responses.some(r=>!r.ok)) throw Error("No se pudo consultar la API");
      const [summary,days]=await Promise.all(responses.map(r=>r.json()));
      setData({summary,days:days.days});
    } catch(e) { setError(e.message); } finally {setLoading(false);}
  }
  useEffect(()=>{refresh()},[]);
  return <main><header><div><p>ECOLÓGICA · LABORATORIO</p><h1>Desperdicio alimentario</h1></div><button disabled={loading} onClick={refresh}>Actualizar</button></header>
    <p>Datos sintéticos para demostrar el flujo CSV → SQL → API → React.</p>
    {error&&<p role="alert">{error}</p>}{loading&&<p role="status">Cargando…</p>}
    {data&&<><section className="cards" aria-label="Indicadores">
      {[["Jornadas",data.summary.dias],["Raciones",data.summary.raciones],["Restos (g)",data.summary.restos_g],["g por ración",data.summary.g_por_racion]].map(([label,value])=><article key={label}><span>{label}</span><strong>{formatMetric(value)}</strong></article>)}
    </section><section><h2>Historial</h2><table><caption>Mediciones diarias ficticias</caption><thead><tr><th scope="col">Fecha</th><th scope="col">Raciones</th><th scope="col">Restos (g)</th></tr></thead><tbody>{data.days.map(d=><tr key={d.date}><td>{d.date}</td><td>{d.servings}</td><td>{d.waste_g}</td></tr>)}</tbody></table></section></>}
  </main>;
}
createRoot(document.getElementById("root")).render(<App/>);
