// static/js/charts.js

// 1. Initialize Leaflet map centered on Orange County
const map = L.map('map').setView([33.6595, -117.9988], 11);
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png').addTo(map);

// Add surf spot markers
const spots = {{ spots | tojson }};
spots.forEach(spot => {
  L.marker([spot.lat, spot.lng])
    .addTo(map)
    .bindPopup(`<b>${spot.name}</b>`);
});

// 2. Fetch and display surf data
async function loadSurfData(spotName) {
  const res = await fetch(`/api/surf/${spotName}`);
  const data = await res.json();
  const hours = data.hours.slice(0, 24);

  const labels = hours.map(h => new Date(h.time).getHours() + ':00');
  const waveHeights = hours.map(h => h.waveHeight?.sg || 0);

  // Draw chart
  new Chart(document.getElementById('wave-chart'), {
    type: 'line',
    data: {
      labels,
      datasets: [{ label: 'Wave Height (m)',
        data: waveHeights, borderColor: '#00A8E8', fill: true }]
    }
  });
}

// 3. Export CSV
async function exportCSV() {
  const spot = document.getElementById('spot-selector').value;
  const res = await fetch(`/api/export/${spot}`);
  const data = await res.json();
  window.open(data.file);
}

// Load data on page start and spot change
document.getElementById('spot-selector')
  .addEventListener('change', e => loadSurfData(e.target.value));
loadSurfData('Newport Beach');
