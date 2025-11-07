function num(id) {
  const v = parseFloat(document.getElementById(id).value);
  return isNaN(v) ? 0 : v;
}

async function calcular() {
  const payload = {
    energia_kwh: num("energia_kwh"),
    gasolina_l: num("gasolina_l"),
    etanol_l: num("etanol_l"),
    diesel_l: num("diesel_l"),
    lpg_kg: num("lpg_kg"),
    ngas_m3: num("ngas_m3"),
    distancia_km: num("distancia_km"),
    bus_pkm: num("bus_pkm"),
    metro_pkm: num("metro_pkm"),
    voo_curto_pkm: num("voo_curto_pkm"),
    voo_medio_pkm: num("voo_medio_pkm"),
    voo_longo_pkm: num("voo_longo_pkm"),
  };

  const resp = await fetch("/api/calc", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await resp.json();

  const res = document.getElementById("resultado");
  let html = `<h3>Resultado</h3>`;
  html += `<p><strong>Total:</strong> ${data.total_kgco2e.toFixed(2)} kgCO₂e (${data.total_tco2e.toFixed(4)} tCO₂e)</p>`;
  html += `<p><strong>Créditos necessários:</strong> ${data.credits.toFixed(4)} (1 crédito = 1 tCO₂e)</p>`;

  html += `<h4>Detalhamento (kgCO₂e)</h4><ul>`;
  Object.entries(data.breakdown_kg).forEach(([k, v]) => (html += `<li>${k}: ${v}</li>`));
  html += `</ul>`;

  html += `<h4>Custo estimado (R$)</h4><ul>`;
  Object.entries(data.costs_brl).forEach(([k, v]) => (html += `<li>${k}: R$ ${v.toFixed(2)}</li>`));
  html += `</ul>`;

  res.innerHTML = html;
}

document.getElementById("btnCalc").addEventListener("click", calcular);
