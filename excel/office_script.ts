// Excel pe web / desktop (Automate > New Script). Metoda: Math.random din Office Scripts.
// O repetare = o foaie "rep_01".."rep_50" cu matrice 2000 x 2000 (4.000.000 valori), scrisă pe blocuri de rânduri.
function main(workbook: ExcelScript.Workbook) {
  const SIDE = 2000, REPS = 50, ROWS_PER_CHUNK = 100;
  for (let rep = 1; rep <= REPS; rep++) {
    const name = "rep_" + String(rep).padStart(2, "0");
    const sheet = workbook.getWorksheet(name) ?? workbook.addWorksheet(name);
    for (let r0 = 0; r0 < SIDE; r0 += ROWS_PER_CHUNK) {
      const n = Math.min(ROWS_PER_CHUNK, SIDE - r0);
      const rows: number[][] = [];
      for (let i = 0; i < n; i++) {
        const row: number[] = [];
        for (let j = 0; j < SIDE; j++) row.push(Math.floor(Math.random() * 10));
        rows.push(row);
      }
      sheet.getRangeByIndexes(r0, 0, n, SIDE).setValues(rows);
    }
  }
}
