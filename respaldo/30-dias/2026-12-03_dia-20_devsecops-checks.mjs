// Entrenamiento · Día 20 — controles DevSecOps de Reparto de Deudas (sin dependencias).
// Uso: node scripts/devsecops-checks.mjs [raíz]   → sale con 1 si algún control BLOQUEA.
import { readFileSync, existsSync, readdirSync, statSync } from "node:fs";
import { join, extname } from "node:path";

const raiz = process.argv[2] || ".";
const res = [];
const ok = (id, msg) => res.push({ id, nivel: "OK", msg });
const fallo = (id, msg) => res.push({ id, nivel: "BLOQUEA", msg });
const aviso = (id, msg) => res.push({ id, nivel: "AVISO", msg });
const leer = (p) => (existsSync(join(raiz, p)) ? readFileSync(join(raiz, p), "utf8") : null);

function archivos(dir, exts, fuera = ["node_modules", ".git", "android/app/build", "dist"]) {
  const out = [];
  const abs = join(raiz, dir);
  if (!existsSync(abs)) return out;
  for (const n of readdirSync(abs)) {
    const rel = join(dir, n);
    if (fuera.some((f) => rel.startsWith(f))) continue;
    const st = statSync(join(raiz, rel));
    if (st.isDirectory()) out.push(...archivos(rel, exts, fuera));
    else if (exts.includes(extname(n))) out.push(rel);
  }
  return out;
}

// DS-08 · Capacitor fuera de las versiones de CVE-2026-103922 (8.0.0–8.4.2 y 8.5.0)
const lock = JSON.parse(leer("package-lock.json") || "{}");
for (const pkg of ["@capacitor/android", "@capacitor/core"]) {
  const v = lock.packages?.[`node_modules/${pkg}`]?.version;
  if (!v) { aviso("DS-08", `${pkg} no aparece en package-lock.json`); continue; }
  const [M, m, p] = v.split(".").map(Number);
  const vulnerable = M === 8 && ((m < 4) || (m === 4 && p <= 2) || (m === 5 && p === 0));
  vulnerable ? fallo("DS-08", `${pkg} ${v} está afectado por CVE-2026-103922: subir a 8.4.3 o 8.5.1+`)
             : ok("DS-08", `${pkg} ${v} fuera del rango vulnerable`);
}

// DS-11 · allowBackup desactivado en el manifiesto (la copia es solo el JSON que exporta el usuario)
const manifiesto = leer("android/app/src/main/AndroidManifest.xml");
if (!manifiesto) aviso("DS-11", "No hay AndroidManifest.xml");
else if (/android:allowBackup\s*=\s*"false"/.test(manifiesto)) ok("DS-11", "allowBackup=false");
else fallo("DS-11", 'Falta android:allowBackup="false" en <application>');

// DS-12 · Sin tráfico en claro
if (manifiesto && /usesCleartextTraffic\s*=\s*"true"/.test(manifiesto)) fallo("DS-12", "usesCleartextTraffic=true");
else if (manifiesto) ok("DS-12", "Sin usesCleartextTraffic=true");

// DS-09 · CSP estricta en index.html
const indice = ["www/index.html", "public/index.html", "index.html"].map(leer).find(Boolean);
const csp = indice?.match(/http-equiv=["']Content-Security-Policy["'][^>]*?content="([^"]+)"/i)?.[1];
if (!csp) fallo("DS-09", "No hay meta Content-Security-Policy en index.html");
else if (/unsafe-inline|unsafe-eval/.test(csp.match(/script-src[^;]*/)?.[0] || "")) fallo("DS-09", "script-src permite unsafe-inline o unsafe-eval");
else if (!/script-src\s+'self'/.test(csp) && !/default-src\s+'self'/.test(csp)) fallo("DS-09", "script-src no es 'self'");
else ok("DS-09", "CSP con script-src 'self' y sin unsafe-*");

// DS-03 y DS-04 · innerHTML con datos y eval / new Function
const fuentes = archivos(".", [".js", ".mjs", ".ts", ".html"]).filter((f) => !f.includes("devsecops-checks"));
let sinks = 0, evals = 0;
for (const f of fuentes) {
  const t = readFileSync(join(raiz, f), "utf8");
  for (const [i, l] of t.split("\n").entries()) {
    const vacío = /\.(innerHTML|outerHTML)\s*=\s*(""|''|``)\s*;?\s*$/.test(l.trim());
    if (/\.(innerHTML|outerHTML)\s*=(?!=)/.test(l) && !vacío && !/devsecops-ok/.test(l)) {
      sinks++; fallo("DS-03", `${f}:${i + 1} usa innerHTML; usar textContent (o marcar // devsecops-ok si es texto fijo)`);
    }
    if (/\beval\s*\(|new\s+Function\s*\(/.test(l)) { evals++; fallo("DS-04", `${f}:${i + 1} usa eval o new Function`); }
  }
}
if (!sinks) ok("DS-03", "Sin innerHTML con datos");
if (!evals) ok("DS-04", "Sin eval ni new Function");

// DS-14 · Acciones fijadas por SHA completo y permisos mínimos en workflows
for (const wf of archivos(".github/workflows", [".yml", ".yaml"], [])) {
  const t = readFileSync(join(raiz, wf), "utf8");
  for (const [i, l] of t.split("\n").entries()) {
    const u = l.match(/^\s*-?\s*uses:\s*([^\s#]+)/);
    if (u && !u[1].startsWith("./") && !/@[0-9a-f]{40}$/.test(u[1])) fallo("DS-14", `${wf}:${i + 1} ${u[1]} no está fijada por SHA de 40 caracteres`);
  }
  if (!/^permissions:/m.test(t)) fallo("DS-15", `${wf} no declara permissions: (hereda permisos amplios)`);
  if (/pull_request_target/.test(t)) fallo("DS-16", `${wf} usa pull_request_target`);
  if (/ci:\s*(restore|cleanup)/i.test(t)) aviso("DS-17", `${wf} contiene un mensaje tipo wfx-loot: revisar historial`);
}
if (!res.some((r) => r.id === "DS-14" && r.nivel === "BLOQUEA")) ok("DS-14", "Todas las acciones fijadas por SHA");

// DS-19 · Patrones de secretos en el código y archivos que nunca deben subirse
const patrones = [
  [/-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----/, "clave privada"],
  [/ghp_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{60,}/, "token de GitHub"],
  [/npm_[A-Za-z0-9]{36}/, "token de npm"],
  [/sb_secret_[A-Za-z0-9_-]{20,}|service_role/, "clave de servicio de Supabase"],
  [/storePassword\s*[=:]\s*["']?[^\s"'$]+/, "contraseña del keystore"],
];
let secretos = 0;
for (const f of archivos(".", [".js", ".mjs", ".ts", ".json", ".gradle", ".properties", ".xml", ".yml", ".yaml", ".env", ".html"])) {
  const t = readFileSync(join(raiz, f), "utf8");
  for (const [re, qué] of patrones) if (re.test(t) && !f.includes("devsecops-checks")) { secretos++; fallo("DS-19", `${f} parece contener ${qué}`); }
}
for (const f of archivos(".", [".jks", ".keystore", ".p12", ".pem"])) { secretos++; fallo("DS-20", `${f} es un almacén de claves dentro del repo`); }
if (!secretos) ok("DS-19", "Sin patrones de secretos ni keystores en el repo");

// Informe
const icono = { OK: "✔", AVISO: "!", BLOQUEA: "✖" };
for (const r of res) console.log(`${icono[r.nivel]} ${r.id.padEnd(6)} ${r.nivel.padEnd(8)} ${r.msg}`);
const bloqueos = res.filter((r) => r.nivel === "BLOQUEA").length;
console.log(`\n${bloqueos ? bloqueos + " bloqueo(s): el PR no se fusiona." : "Sin bloqueos."}`);
process.exit(bloqueos ? 1 : 0);
