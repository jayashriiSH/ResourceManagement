// map.js - MINIMAL VERSION (works with your current setup)
const map = L.map('map').setView([12.823201, 80.043321], 17);

// Add the OpenStreetMap tile layer
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
}).addTo(map);

// Your Supabase credentials
const supabaseUrl = 'https://nldiqwhwcbrrimfditvs.supabase.co';
const supabaseKey = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im5sZGlxd2h3Y2JycmltZmRpdHZzIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjQ4NDg2MzMsImV4cCI6MjA4MDQyNDYzM30.937RgFMNKhvJJowh7AqW4ydL2A4xwtKLtjzc5KWlAVA';

// Wait for page to load
document.addEventListener('DOMContentLoaded', () => {
    console.log('Map loading...');
    
    if (typeof supabase === 'undefined') {
        console.error('Supabase not loaded');
        return;
    }
    
    const { createClient } = supabase;
    const supabaseClient = createClient(supabaseUrl, supabaseKey);
    
    fetchDataAndShowOnMap(supabaseClient);
    
    // Refresh every 30 seconds
    setInterval(() => fetchDataAndShowOnMap(supabaseClient), 30000);
});

async function fetchDataAndShowOnMap(client) {
    try {
        // Get all campus locations
        const { data: locations, error } = await client
            .from('campus_locations')
            .select('*');
        
        if (error) {
            console.error('Supabase error:', error);
            return;
        }
        
        console.log('Locations found:', locations);
        
        // Clear old markers
        map.eachLayer((layer) => {
            if (layer instanceof L.Marker) {
                map.removeLayer(layer);
            }
        });
        
        // Add markers for each location
        locations.forEach(location => {
            // If location has no coordinates, use default
            const lat = location.latitude || 12.823201 + (Math.random() * 0.001);
            const lng = location.longitude || 80.043321 + (Math.random() * 0.001);
            
            // Calculate percentage (default max_capacity to 100 if not set)
            const maxCap = location.max_capacity || 100;
            const percentage = (location.current_occupancy / maxCap) * 100;
            
            // Get color
            let color = 'gray'; // default
            if (percentage < 50) color = 'green';
            else if (percentage < 80) color = 'orange';
            else color = 'red';
            
            // Create marker
            const marker = L.marker([lat, lng])
                .addTo(map)
                .bindPopup(`
                    <b>${location.name}</b><br>
                    Occupancy: ${location.current_occupancy} / ${maxCap}<br>
                    Status: ${getStatus(percentage)}
                `);
            
            // Add colored circle
            L.circle([lat, lng], {
                color: color,
                fillColor: color,
                fillOpacity: 0.5,
                radius: 20
            }).addTo(map);
        });
        
    } catch (error) {
        console.error('Error:', error);
    }
}

function getStatus(percentage) {
    if (percentage < 50) return 'Low';
    if (percentage < 80) return 'Medium';
    return 'High';
}