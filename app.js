import { createClient } from "https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2/+esm";

const SUPABASE_URL = "https://onqgozfdmwmkadeejnao.supabase.co";
const SUPABASE_PUBLISHABLE_KEY = "sb_publishable_NoEhbU4WiISSgL1ghLUvyw_l-xnMNR8";

const supabase = createClient(SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY);

const currency = new Intl.NumberFormat("ru-RU", {
  style: "currency",
  currency: "KZT",
  maximumFractionDigits: 0,
});

const dateFormatter = new Intl.DateTimeFormat("ru-RU", {
  day: "2-digit",
  month: "short",
  hour: "2-digit",
  minute: "2-digit",
});

async function loadOrders() {
  const { data, error } = await supabase
    .from("orders")
    .select("order_number, customer_name, total_summ, status, created_at, utm_source, telegram_alert_sent")
    .order("created_at", { ascending: true });

  if (error) throw error;
  return data ?? [];
}

function renderStats(orders) {
  const totalRevenue = orders.reduce((sum, order) => sum + Number(order.total_summ || 0), 0);
  const highValue = orders.filter((order) => Number(order.total_summ) > 50000).length;
  const alerted = orders.filter((order) => order.telegram_alert_sent).length;
  const avgCheck = orders.length ? totalRevenue / orders.length : 0;

  const stats = [
    ["Всего заказов", orders.length, "Синк из RetailCRM в Supabase"],
    ["Выручка", currency.format(totalRevenue), "Сумма по всем заказам"],
    ["Заказы > 50 000", highValue, "По ним уходит Telegram alert"],
    ["Средний чек", currency.format(avgCheck), `Уведомлений отправлено: ${alerted}`],
  ];

  document.getElementById("stats").innerHTML = stats
    .map(
      ([label, value, note]) => `
        <article class="stat-card">
          <div class="stat-label">${label}</div>
          <div class="stat-value">${value}</div>
          <div class="stat-note">${note}</div>
        </article>
      `,
    )
    .join("");
}

function buildOrdersByDay(orders) {
  const map = new Map();
  for (const order of orders) {
    const key = new Date(order.created_at).toISOString().slice(0, 10);
    map.set(key, (map.get(key) || 0) + 1);
  }
  return [...map.entries()].map(([date, count]) => ({ date, count }));
}

function buildOrdersBySource(orders) {
  const map = new Map();
  for (const order of orders) {
    const source = order.utm_source || "unknown";
    map.set(source, (map.get(source) || 0) + 1);
  }
  return [...map.entries()].sort((a, b) => b[1] - a[1]);
}

function renderOrdersChart(orders) {
  const grouped = buildOrdersByDay(orders);
  new Chart(document.getElementById("ordersChart"), {
    type: "line",
    data: {
      labels: grouped.map((entry) => entry.date),
      datasets: [
        {
          label: "Заказы",
          data: grouped.map((entry) => entry.count),
          borderColor: "#316cff",
          backgroundColor: "rgba(49, 108, 255, 0.15)",
          fill: true,
          tension: 0.35,
          borderWidth: 3,
          pointRadius: 4,
        },
      ],
    },
    options: {
      responsive: true,
      plugins: { legend: { display: false } },
    },
  });
}

function renderSourceChart(orders) {
  const grouped = buildOrdersBySource(orders);
  new Chart(document.getElementById("sourceChart"), {
    type: "doughnut",
    data: {
      labels: grouped.map(([source]) => source),
      datasets: [
        {
          data: grouped.map(([, count]) => count),
          backgroundColor: ["#316cff", "#11b5ae", "#ffb020", "#7e57c2", "#ff5a5f", "#adb5bd"],
          borderWidth: 0,
        },
      ],
    },
    options: {
      responsive: true,
      plugins: { legend: { position: "bottom" } },
    },
  });
}

function renderTable(orders) {
  const rows = [...orders]
    .sort((a, b) => new Date(b.created_at) - new Date(a.created_at))
    .slice(0, 12);
  const tbody = document.getElementById("ordersBody");

  if (!rows.length) {
    tbody.innerHTML = `<tr><td class="empty" colspan="5">Пока нет данных</td></tr>`;
    return;
  }

  tbody.innerHTML = rows
    .map(
      (order) => `
      <tr>
        <td>${order.order_number}</td>
        <td>${order.customer_name ?? "Без имени"}</td>
        <td>${currency.format(order.total_summ ?? 0)}</td>
        <td><span class="badge">${order.status ?? "unknown"}</span></td>
        <td>${dateFormatter.format(new Date(order.created_at))}</td>
      </tr>
    `,
    )
    .join("");
}

async function init() {
  try {
    const orders = await loadOrders();
    renderStats(orders);
    renderOrdersChart(orders);
    renderSourceChart(orders);
    renderTable(orders);
  } catch (error) {
    document.getElementById("stats").innerHTML = `
      <article class="stat-card">
        <div class="stat-label">Ошибка</div>
        <div class="stat-note">${error.message}</div>
      </article>
    `;
  }
}

init();
