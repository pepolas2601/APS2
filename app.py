from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# --------- FATORES E PREÇOS (mesmos da versão CLI) ---------
EMISSION_FACTORS = {
    "electricity.kwh": 0.092,   # kgCO2e/kWh
    "gasoline.l": 2.31,         # kgCO2e/L
    "ethanol.l": 0.75,          # kgCO2e/L (ilustrativo)
    "diesel.l": 2.68,           # kgCO2e/L
    "lpg.kg": 2.98,             # kgCO2e/kg
    "ngas.m3": 1.90,            # kgCO2e/m³
    "bus.pkm": 0.089,           # kgCO2e/p.km
    "metro_train.pkm": 0.041,   # kgCO2e/p.km
    "flight.short.pkm": 0.15,
    "flight.medium.pkm": 0.12,
    "flight.long.pkm": 0.10,
    # média carro por km (caso use pela UI):
    "car.km": 0.192,
}

PROJECT_PRICES_BRL = {
    "Reflorestamento / Aflorestamento": 75.0,
    "REDD+ (Proteção florestal)": 70.0,
    "Energia Renovável (eólica/solar)": 55.0,
    "Eficiência Energética / Indústria": 60.0,
    "Cookstoves / Social": 45.0,
}

@app.route("/")
def home():
    # entrega o HTML
    return render_template("index.html")

@app.route("/api/calc", methods=["POST"])
def calc():
    """
    Recebe JSON com os campos:
    energia_kwh, gasolina_l, diesel_l, etanol_l, lpg_kg, ngas_m3,
    distancia_km, bus_pkm, metro_pkm, voo_curto_pkm, voo_medio_pkm, voo_longo_pkm
    (todos opcionais; se ausentes, valem 0)
    """
    data = request.get_json(force=True) or {}
    # pega valores (ou 0)
    v = lambda k: float(data.get(k, 0) or 0)

    # emissões por item
    breakdown = {}
    def add(name, kg):
        if kg > 0:
            breakdown[name] = round(kg, 3)

    # Energia
    add("Eletricidade (kWh)", v("energia_kwh") * EMISSION_FACTORS["electricity.kwh"])

    # Combustíveis diretos
    add("Gasolina (L)", v("gasolina_l") * EMISSION_FACTORS["gasoline.l"])
    add("Etanol (L)", v("etanol_l") * EMISSION_FACTORS["ethanol.l"])
    add("Diesel (L)", v("diesel_l") * EMISSION_FACTORS["diesel.l"])
    add("GLP (kg)", v("lpg_kg") * EMISSION_FACTORS["lpg.kg"])
    add("Gás Natural (m³)", v("ngas_m3") * EMISSION_FACTORS["ngas.m3"])

    # Transporte (carro por km – fator médio)
    add("Carro (km)", v("distancia_km") * EMISSION_FACTORS["car.km"])

    # Transporte público
    add("Ônibus (p.km)", v("bus_pkm") * EMISSION_FACTORS["bus.pkm"])
    add("Metrô/Trem (p.km)", v("metro_pkm") * EMISSION_FACTORS["metro_train.pkm"])

    # Voos
    add("Voos curtos (p.km)", v("voo_curto_pkm") * EMISSION_FACTORS["flight.short.pkm"])
    add("Voos médios (p.km)", v("voo_medio_pkm") * EMISSION_FACTORS["flight.medium.pkm"])
    add("Voos longos (p.km)", v("voo_longo_pkm") * EMISSION_FACTORS["flight.long.pkm"])

    total_kg = round(sum(breakdown.values()), 3)
    total_t = round(total_kg / 1000.0, 4)
    credits = total_t

    costs = {name: round(price * credits, 2) for name, price in PROJECT_PRICES_BRL.items()}    #BRL = Real Brasileiro

    # resposta JSON
    return jsonify({
        "breakdown_kg": breakdown,
        "total_kgco2e": total_kg,
        "total_tco2e": total_t,
        "credits": credits,
        "costs_brl": costs,
        "note": "Fatores ilustrativos; ajuste conforme sua metodologia."
    })

if __name__ == "__main__":
    # debug=True só em desenvolvimento
    app.run(host="127.0.0.1", port=5000, debug=True)
