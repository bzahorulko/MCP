// JavaScript-адаптація functions.py для публічної сторінки (GitHub Pages не запускає Python).
(function (root) {
  const round1 = (x) => Math.round(x * 10) / 10;
  const find = (d, id) => d.equipment.find((i) => i.id === id);
  const cost = (d, i) =>
    i.price_uah + i.energy_kwh_year * d.assumptions.tariff_uah_per_kwh * d.assumptions.years;

  function index(d, item) {
    let sum = 0;
    for (const [key, rule] of Object.entries(d.criteria)) {
      const v = d.equipment.map((i) => i[key]);
      const lo = Math.min(...v), hi = Math.max(...v);
      const n = hi === lo ? 1 : rule.better === "max" ? (item[key] - lo) / (hi - lo) : (hi - item[key]) / (hi - lo);
      sum += n * rule.weight * 100;
    }
    return sum;
  }

  function overview(d) {
    return {
      note: d.note, category: d.category, items: d.equipment,
      evaluations: d.equipment.map((i) => ({
        id: i.id, name: i.name, index: round1(index(d, i)),
        total_cost_uah: Math.round(cost(d, i)), years: d.assumptions.years,
      })),
    };
  }

  function compare(d, first, second) {
    const a = find(d, first), b = find(d, second);
    const ia = index(d, a), ib = index(d, b);
    const differences = {};
    for (const k of Object.keys(d.criteria)) differences[k] = a[k] - b[k];
    return {
      first, second, differences,
      total_cost_difference_uah: Math.round(cost(d, a) - cost(d, b)),
      index_difference: round1(ia - ib),
      higher_index: Math.abs(ia - ib) < 1e-9 ? "TIE" : ia > ib ? first : second,
    };
  }

  root.Calc = { overview, compare };
})(globalThis);
