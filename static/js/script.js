const socket = io();

socket.on('connect', () => {
    console.log('Connected');
});

function initMap() {
    const map = L.map('map').setView([9.0820, 8.6753], 6);  // Center on Nigeria
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: 'Leaflet | OpenStreetMap'
    }).addTo(map);

    // Realistic mock sites with coords (e.g., Nigerian cities)
    const sites = [
        {name: 'Lagos-001', lat: 6.5244, lng: 3.3792, status: 'Online'},
        {name: 'Abuja-002', lat: 9.0579, lng: 7.4951, status: 'Offline'},
        {name: 'Kano-003', lat: 12.0022, lng: 8.5919, status: 'Online'},
        {name: 'Ibadan-004', lat: 7.3775, lng: 3.9470, status: 'Diesel'},
        {name: 'Benin City-005', lat: 6.3349, lng: 5.6037, status: 'Online'},
        // Add more for realism
    ];

    sites.forEach(site => {
        const color = site.status === 'Online' ? 'green' : site.status === 'Offline' ? 'red' : 'orange';
        L.marker([site.lat, site.lng], {
            icon: L.divIcon({html: `<div style="background-color: ${color}; width: 20px; height: 20px; border-radius: 50%;"></div>`})
        }).addTo(map).bindPopup(`${site.name} - Status: ${site.status}`);
    });
}

function initChart(canvasId, type, data) {
    new Chart(document.getElementById(canvasId), {
        type: type,
        data: data,
        options: { responsive: true }
    });
}

// Example usage in HTML: <canvas id="slaTrend"></canvas>
// Call initChart('slaTrend', 'line', {labels: [...], datasets: [...]});

// Refresh button
document.getElementById('refresh').addEventListener('click', () => {
    socket.emit('refresh_data');
});

socket.on('update', (data) => {
    // Update UI with new data
    document.getElementById('uptime').innerText = data.uptime;
});

function initChart(id, type, config) {
    const ctx = document.getElementById(id).getContext('2d');
    new Chart(ctx, {
        type: type,
        data: config,
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true
                }
            },
            plugins: {
                legend: {
                    display: type !== 'pie'
                }
            }
        }
    });
}

// Optional: Refresh button functionality (reload page for demo)
document.addEventListener('DOMContentLoaded', function() {
    const refreshButton = document.getElementById('refresh');
    if (refreshButton) {
        refreshButton.addEventListener('click', function() {
            location.reload();
        });
    }
});