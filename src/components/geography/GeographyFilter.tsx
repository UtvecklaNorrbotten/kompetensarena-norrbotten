type RegionName = string | { name: string };

export function GeographyFilter({ regions, value, onChange }: {
  regions: Record<string, RegionName>;
  value: string;
  onChange: (code: string) => void;
}) {
  const options = Object.entries(regions)
    .map(([code, entry]) => ({ code, name: typeof entry === "string" ? entry : entry.name }))
    .sort((a, b) => a.name.localeCompare(b.name, "sv"));
  const county = value.length === 4 ? value.slice(0, 2) : value;
  const counties = options.filter(r => r.code.length !== 4);
  const municipalities = options.filter(r => r.code.length === 4 && r.code.startsWith(county));
  const national = counties.filter(r => r.code === "00");
  const other = counties.filter(r => r.code !== "00");
  const field = "mt-2 block w-full min-w-0 rounded-md border bg-surface px-3 py-2 text-base font-normal";
  return (
    <div className="grid min-w-0 gap-4 text-sm font-medium">
      <label>Län
        <select className={field} value={county} disabled={!counties.length}
          onChange={event => onChange(event.target.value)}>
          {!counties.length && <option value={county}>Hämtar områden…</option>}
          {[...national, ...other].map(r => <option key={r.code} value={r.code}>{r.name}</option>)}
        </select>
      </label>
      <label>Kommun
        <select className={field} value={value} disabled={!municipalities.length}
          onChange={event => onChange(event.target.value)}>
          <option value={county}>{county === "00" ? "Välj först ett län" : "Hela länet"}</option>
          {municipalities.map(r => <option key={r.code} value={r.code}>{r.name}</option>)}
        </select>
      </label>
    </div>
  );
}
