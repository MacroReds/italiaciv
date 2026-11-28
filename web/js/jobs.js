// Posti di lavoro per settore (`jobs`): addetti delle imprese dove sta l'unità locale (ISTAT ASIA) e, per
// l'agricoltura, occupati dove abitano (censimento). Le quote per settore e i quozienti di localizzazione si fanno
// sul loro totale, non sugli occupati residenti: Milano ha il 124% di posti rispetto ai residenti occupati
// (pendolari), Rieti il 66%, e dividere per gli occupati gonfiava o sgonfiava tutte le quote.
export function jobsTotal(o) {
  let t = 0, any = false;
  for (const v of Object.values(o?.jobs || {})) if (Number.isFinite(v)) { t += v; any = true; }
  return any && t > 0 ? t : null;
}
