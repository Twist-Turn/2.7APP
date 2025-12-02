function renderCombinedForecastChart(canvasId, history, forecast) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return;

  const historyLabels = history.map(p => p.date);
  const historyPrices = history.map(p => p.price);

  const forecastLabels = forecast.map(p => p.date);
  const forecastPrices = forecast.map(p => p.price);

  const data = {
    labels: [...historyLabels, ...forecastLabels],
    datasets: [
      {
        label: "History",
        data: [...historyPrices, ...Array(forecastPrices.length).fill(null)],
        borderWidth: 2,
        tension: 0.2,
      },
      {
        label: "Forecast",
        data: [...Array(historyPrices.length).fill(null), ...forecastPrices],
        borderWidth: 2,
        borderDash: [5, 5],
        tension: 0.2,
      }
    ]
  };

  new Chart(ctx, {
    type: "line",
    data,
    options: {
      responsive: true,
      plugins: {
        legend: { position: "bottom" },
        tooltip: { mode: "index", intersect: false }
      },
      interaction: {
        mode: "index",
        intersect: false
      },
      scales: {
        x: { ticks: { maxTicksLimit: 10 } },
        y: { beginAtZero: false }
      }
    }
  });
}
