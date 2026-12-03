"""
Generación de datos simulados – Proyecto Final, Caso 1 (Banca Horizonte).

Los datos son SIMULADOS con fines académicos. Se calibraron con cifras públicas
del sistema bancario panameño (APC Experian / SBP, 2025-2026):
  - Morosidad sobre saldo: tarjetas de crédito ≈ 8.5 %, préstamos personales ≈ 4.2 %,
    hipotecas ≈ 4.7 %, autos ≈ 2.3 %  (APC Experian, mayo 2026).
  - Morosidad > 90 días del sistema ≈ 3.3 % (SBP, diciembre 2025).
Cada sucursal guarda sus archivos con criterios distintos (formato de fecha,
separador, nombres de producto), tal como plantea el caso.
Semilla fija (2026) para que los resultados sean reproducibles.
"""
import numpy as np, pandas as pd
from pathlib import Path
rng = np.random.default_rng(2026)
BASE = Path(__file__).resolve().parent / "crudos"
BASE.mkdir(parents=True, exist_ok=True)

SUC = {"Panamá": 1.00, "David": 0.42, "Colón": 0.36}          # tamaño relativo
PROD = {  # monto medio, sd log, tasa anual, plazo, LGD, peso en colocación
    "Préstamo personal": dict(monto=12000, sd=.45, tasa=.115, plazo=72,  peso=.34),
    "Tarjeta de crédito": dict(monto=3200,  sd=.55, tasa=.36,  plazo=0,   peso=.30),
    "Hipotecario":        dict(monto=95000, sd=.35, tasa=.065, plazo=300, peso=.12),
    "Auto":               dict(monto=26000, sd=.30, tasa=.085, plazo=72,  peso=.24),
}
meses = pd.period_range("2024-12", "2026-11", freq="M")

# ---------- 1) Colocaciones (desembolsos) por sucursal: 24 meses ----------
reg = []
for suc, tam in SUC.items():
    for i, m in enumerate(meses):
        estac = 1 + 0.08*np.sin(2*np.pi*(m.month-3)/12) + (0.12 if m.month == 12 else 0)
        crec = 1 + 0.012*i
        for prod, p in PROD.items():
            n = rng.poisson(95*tam*p["peso"]*estac*crec * (1.25 if prod=="Tarjeta de crédito" and i>=18 else 1))
            montos = rng.lognormal(np.log(p["monto"]), p["sd"], n)
            for mt in montos:
                dia = int(rng.integers(1, 28))
                reg.append((suc, f"{m.year}-{m.month:02d}-{dia:02d}", prod, round(float(mt), 2)))
col = pd.DataFrame(reg, columns=["sucursal", "fecha", "producto", "monto"])

# Panamá: formato limpio ISO, coma como separador
pa = col[col.sucursal == "Panamá"].drop(columns="sucursal")
pa.to_csv(BASE/"ventas_panama.csv", index=False, encoding="utf-8")

# David: fecha dd/mm/aaaa, códigos de producto, monto como texto con $ y comas, duplicados y vacíos
cod = {"Préstamo personal": "PP", "Tarjeta de crédito": "TC", "Hipotecario": "HIP", "Auto": "AUTO"}
dv = col[col.sucursal == "David"].copy()
dv["Fecha"] = pd.to_datetime(dv.fecha).dt.strftime("%d/%m/%Y")
dv["Tipo_Producto"] = dv.producto.map(cod)
dv["Monto_USD"] = dv.monto.map(lambda x: f"${x:,.2f}")
dv = dv[["Fecha", "Tipo_Producto", "Monto_USD"]]
dup = dv.sample(frac=.02, random_state=1)
dv = pd.concat([dv, dup]).sample(frac=1, random_state=2)
dv.loc[dv.sample(frac=.01, random_state=3).index, "Monto_USD"] = ""
dv.to_csv(BASE/"ventas_david.csv", index=False, encoding="utf-8")

# Colón: separador ';', decimal ',', mayúsculas sin tildes
nm = {"Préstamo personal": "PRESTAMO PERSONAL", "Tarjeta de crédito": "TARJETA CREDITO", "Hipotecario": "HIPOTECA", "Auto": "AUTO"}
co = col[col.sucursal == "Colón"].copy()
co["FECHA_DESEMBOLSO"] = pd.to_datetime(co.fecha).dt.strftime("%Y/%m/%d")
co["PRODUCTO"] = co.producto.map(nm)
co["MONTO"] = co.monto.map(lambda x: f"{x:.2f}".replace(".", ","))
co[["FECHA_DESEMBOLSO", "PRODUCTO", "MONTO"]].to_csv(BASE/"ventas_colon.csv", index=False, sep=";", encoding="utf-8")

# ---------- 2) Cartera vigente al 30-nov-2026 (nivel préstamo) ----------
N = 6000
suc = rng.choice(list(SUC), N, p=np.array(list(SUC.values()))/sum(SUC.values()))
prod = rng.choice(list(PROD), N, p=[.36, .34, .10, .20])
edad = np.clip(rng.normal(39, 11, N), 21, 75).round()
ingreso = np.clip(rng.lognormal(np.log(1300), .5, N), 450, 15000).round(2)
antig = np.clip(rng.exponential(5, N), 0, 30).round(1)
endeud = np.clip(rng.beta(2.4, 4.5, N) + 0.06*(suc == "Colón"), 0.03, 0.95).round(3)   # cuota / ingreso
atr_prev = rng.poisson(0.35 + 0.5*(prod == "Tarjeta de crédito") + 0.25*(suc == "Colón"), N)
meses_desde = rng.integers(1, 60, N)
fecha_des = (pd.Timestamp("2026-11-30") - pd.to_timedelta(meses_desde*30, unit="D")).strftime("%Y-%m-%d")
monto = np.array([rng.lognormal(np.log(PROD[p]["monto"]), PROD[p]["sd"]) for p in prod]).round(2)
saldo = (monto * np.clip(1 - meses_desde/np.array([PROD[p]["plazo"] or 30 for p in prod])*0.8, 0.15, 1)
         * np.where(prod == "Tarjeta de crédito", rng.uniform(.4, 1, N), 1)).round(2)
tasa = np.array([PROD[p]["tasa"] for p in prod]) + rng.normal(0, .006, N)

# Probabilidad de incumplimiento "verdadera" (log-odds)
b_prod = {"Préstamo personal": 0.05, "Tarjeta de crédito": 0.30, "Hipotecario": 0.10, "Auto": -0.75}
b_suc = {"Panamá": 0.0, "David": 0.10, "Colón": 0.45}
recientes = meses_desde <= 6
lo = (-3.55 + np.vectorize(b_prod.get)(prod) + np.vectorize(b_suc.get)(suc)
      + 3.2*(endeud - .35) + 0.55*atr_prev - 0.028*(edad - 39) - 0.45*np.log(ingreso/1300)
      - 0.05*antig + 0.45*(recientes & np.isin(prod, ["Préstamo personal", "Tarjeta de crédito"])))
pd_true = 1/(1+np.exp(-lo))
u = rng.uniform(size=N)
dias = np.where(u < pd_true, rng.integers(91, 360, N),
        np.where(u < pd_true*1.9, rng.integers(31, 90, N),
        np.where(u < pd_true*3.2, rng.integers(1, 30, N), 0)))
estado = np.select([dias > 90, dias > 30, dias > 0], ["Vencido", "Moroso", "Atraso temprano"], "Al día")
cart = pd.DataFrame(dict(id_prestamo=[f"BH-{i:05d}" for i in range(1, N+1)], sucursal=suc, producto=prod,
    fecha_desembolso=fecha_des, monto_desembolsado=monto, saldo=saldo, tasa_anual=tasa.round(4),
    plazo_meses=[PROD[p]["plazo"] for p in prod], dias_atraso=dias, estado=estado, edad=edad.astype(int),
    ingreso_mensual=ingreso, antiguedad_cliente_anios=antig, endeudamiento=endeud, atrasos_previos_12m=atr_prev))
cart.to_csv(BASE/"cartera_credito.csv", index=False, encoding="utf-8")

# ---------- 3) Metas de colocación (presupuesto) jun–nov 2026 ----------
real = col.assign(mes=pd.to_datetime(col.fecha).dt.to_period("M")).query("mes >= '2026-06'").groupby(["sucursal","mes"]).monto.sum()
fac = {"Panamá": 0.97, "David": 1.08, "Colón": 1.15}   # metas: Colón y David más exigentes
metas = real.reset_index()
metas["meta_colocacion"] = (metas.apply(lambda r: r.monto*fac[r.sucursal]*rng.uniform(.98,1.04), axis=1)/1000).round(-1)*1000
metas["mes"] = metas.mes.astype(str)
metas[["sucursal","mes","meta_colocacion"]].to_csv(BASE/"metas_colocacion.csv", index=False)
print("Colocaciones:", len(col), "| Cartera:", len(cart), "| Archivos en", BASE)
