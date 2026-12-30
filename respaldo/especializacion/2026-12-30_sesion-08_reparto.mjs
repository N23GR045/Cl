// Port mínimo a JavaScript (BigInt) del núcleo de reparto.py para la app. Sin validación: va en la capa de entrada.
import { createHash } from "node:crypto";
const normal = (n) => n.normalize("NFC").trim().toLowerCase();
const sorteo = (gid, p) => createHash("sha256").update(`${gid}\u0000${normal(p)}`, "utf8").digest("hex");

function hamilton(total, pesos, gid, h) {
  const W = Object.values(pesos).reduce((a, w) => a + BigInt(w), 0n);
  const T = BigInt(total), partes = {}, restos = {};
  let suma = 0n;
  for (const [p, w] of Object.entries(pesos)) {
    const num = T * BigInt(w);
    partes[p] = num / W; restos[p] = num % W; suma += partes[p];
  }
  const faltan = Number(T - suma);
  const orden = Object.keys(pesos).sort((a, b) =>
    (restos[b] > restos[a] ? 1 : restos[b] < restos[a] ? -1 : 0) ||
    ((h[normal(a)] ?? 0) - (h[normal(b)] ?? 0)) ||
    (sorteo(gid, a) < sorteo(gid, b) ? -1 : 1));
  for (const p of orden.slice(0, faltan)) partes[p] += 1n;
  return Object.fromEntries(Object.entries(partes).map(([p, v]) => [p, Number(v)])); // ≤ 1e11: Number seguro
}

export function repartir(total, pesos, gid, historial = null) {
  const h = {};
  for (const [k, v] of Object.entries(historial ?? {})) h[normal(k)] = v;
  if (total < 0) {
    const inv = Object.fromEntries(Object.entries(h).map(([k, v]) => [k, -v]));
    return Object.fromEntries(Object.entries(hamilton(-total, pesos, gid, inv)).map(([p, v]) => [p, v === 0 ? 0 : -v]));
  }
  return hamilton(total, pesos, gid, h);
}

// Comprobación con los vectores dorados generados en Python
import { readFileSync } from "node:fs";
let ok = 0, total = 0;
for (const f of ["vectores_dorados.json", "vectores_dorados_r3.json"])
  for (const v of JSON.parse(readFileSync(f, "utf8"))) {
    total++;
    const r = repartir(v.total, v.pesos, v.gasto_id, v.historial);
    if (JSON.stringify(Object.entries(r).sort()) === JSON.stringify(Object.entries(v.partes).sort())) ok++;
    else console.log("DISTINTO", v.gasto_id, r, v.partes);
  }
console.log(`${ok}/${total} vectores dorados iguales en JS`);
