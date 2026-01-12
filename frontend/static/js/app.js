// JavaScript for Weather Data Fetcher UI

document.addEventListener('DOMContentLoaded', function() {
    // Mode switching
    const modeButtons = document.querySelectorAll('.mode-btn');
    const modeContents = document.querySelectorAll('.mode-content');

    modeButtons.forEach(button => {
        button.addEventListener('click', function() {
            const mode = this.dataset.mode;

            // Update active button
            modeButtons.forEach(btn => btn.classList.remove('active'));
            this.classList.add('active');

            // Show corresponding content
            modeContents.forEach(content => {
                content.classList.remove('active');
                if (content.id === `${mode}-mode`) {
                    content.classList.add('active');
                }
            });

            // Hide results
            hideResults();
        });
    });

    // Current weather form
    const currentForm = document.getElementById('current-form');
    currentForm.addEventListener('submit', async function(e) {
        e.preventDefault();
        const location = document.getElementById('current-location').value;
        const units = document.getElementById('current-units').value;
        const lang = document.getElementById('current-lang').value;

        await fetchWeather('/api/weather/current', {
            q: location,
            units: units,
            lang: lang
        });
    });

    // Historical weather form
    const historicalForm = document.getElementById('historical-form');
    historicalForm.addEventListener('submit', async function(e) {
        e.preventDefault();
        const daysBack = document.getElementById('historical-days').value;
        const units = document.getElementById('historical-units').value;
        const viz = document.getElementById('historical-viz').checked;

        const params = {
            lat: 20.2910,
            lon: 85.8456,
            days_back: parseInt(daysBack),
            units: units
        };

        await fetchWeather('/api/weather/historical', params, viz);
    });

    // Forecast weather form
    const forecastForm = document.getElementById('forecast-form');
    forecastForm.addEventListener('submit', async function(e) {
        e.preventDefault();
        const days = document.getElementById('forecast-days').value;
        const exclude = document.getElementById('forecast-exclude').value;
        const units = document.getElementById('forecast-units').value;
        const viz = document.getElementById('forecast-viz').checked;

        const params = {
            lat: 20.2910,
            lon: 85.8456,
            units: units
        };

        if (exclude) {
            params.exclude = exclude;
        }

        await fetchWeather('/api/weather/forecast', params, viz);
    });
});

async function fetchWeather(endpoint, params, visualize = false) {
    showLoading();
    hideResults();

    try {
        const queryString = new URLSearchParams(params).toString();
        const url = `${endpoint}?${queryString}`;

        const response = await fetch(url);

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Failed to fetch weather data');
        }

        const data = await response.json();
        displayResults(data, visualize);

    } catch (error) {
        showError(error.message);
    } finally {
        hideLoading();
    }
}

function displayResults(data, visualize) {
    const resultsSection = document.getElementById('results-section');
    const weatherSummary = document.getElementById('weather-summary');
    const rawData = document.getElementById('raw-data');
    const rawDataContent = document.getElementById('raw-data-content');

    resultsSection.classList.remove('hidden');
    weatherSummary.classList.remove('hidden');
    rawData.classList.remove('hidden');

    // Format and display summary
    const summary = formatWeatherSummary(data);
    weatherSummary.textContent = summary;

    // Display raw data
    rawDataContent.textContent = JSON.stringify(data, null, 2);

    // Scroll to results
    resultsSection.scrollIntoView({ behavior: 'smooth' });

    // Show visualization if requested and data available
    if (visualize && (data.hourly || data.daily)) {
        showVisualization(data);
    }
}

function formatWeatherSummary(data) {
    if (!data) return 'No data available';

    let summary = '';

    if (data.name) {
        // Current weather
        const temp = data.main?.temp || 0;
        const weather = data.weather?.[0]?.main || 'Unknown';
        const humidity = data.main?.humidity || 0;
        const windSpeed = data.wind?.speed || 0;

        summary = `Current Weather in ${data.name}:\n`;
        summary += `  Temperature: ${temp.toFixed(1)}°C\n`;
        summary += `  Conditions: ${weather}\n`;
        summary += `  Humidity: ${humidity}%\n`;
        summary += `  Wind Speed: ${windSpeed} m/s`;
    } else if (data.current) {
        // Historical or forecast
        const current = data.current;
        const temp = current.temp || 0;
        const weather = current.weather?.[0]?.main || 'Unknown';
        const humidity = current.humidity || 0;
        const hourlyCount = data.hourly?.length || 0;
        const dailyCount = data.daily?.length || 0;

        const date = new Date(current.dt * 1000);
        const dateStr = date.toLocaleDateString();

        summary = `Weather Data for ${dateStr}:\n`;
        summary += `  Temperature: ${temp.toFixed(1)}°C\n`;
        summary += `  Conditions: ${weather}\n`;
        summary += `  Humidity: ${humidity}%\n`;
        summary += `  Hourly data points: ${hourlyCount}\n`;
        summary += `  Daily forecasts: ${dailyCount}`;
    }

    return summary;
}

function showVisualization(data) {
    // Create a simple visualization using HTML Canvas
    const vizContainer = document.createElement('div');
    vizContainer.className = 'weather-visualization';
    vizContainer.innerHTML = `
        <h4>Temperature Trend</h4>
        <canvas id="tempChart"></canvas>
    `;

    const rawSection = document.getElementById('raw-data');
    rawSection.parentElement.insertBefore(vizContainer, rawSection);

    // Extract temperature data
    const hourlyData = data.hourly || [];
    const temperatures = hourlyData.map(item => item.temp);
    const times = hourlyData.map(item => {
        const date = new Date(item.dt * 1000);
        return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    });

    // Draw chart
    setTimeout(() => {
        drawChart(temperatures, times);
    }, 100);
}

function drawChart(temperatures, times) {
    const canvas = document.getElementById('tempChart');
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    const width = canvas.width = canvas.parentElement.clientWidth - 40;
    const height = canvas.height = 300;
    const padding = 50;

    // Clear canvas
    ctx.clearRect(0, 0, width, height);

    // Calculate scales
    const maxTemp = Math.max(...temperatures);
    const minTemp = Math.min(...temperatures);
    const tempRange = maxTemp - minTemp || 1;

    // Draw axes
    ctx.strokeStyle = '#666';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(padding, padding);
    ctx.lineTo(padding, height - padding);
    ctx.lineTo(width - padding, height - padding);
    ctx.stroke();

    // Draw temperature line
    ctx.strokeStyle = '#3498db';
    ctx.lineWidth = 3;
    ctx.beginPath();

    const stepX = (width - 2 * padding) / (temperatures.length - 1);

    temperatures.forEach((temp, index) => {
        const x = padding + index * stepX;
        const y = height - padding - ((temp - minTemp) / tempRange) * (height - 2 * padding);

        if (index === 0) {
            ctx.moveTo(x, y);
        } else {
            ctx.lineTo(x, y);
        }

        // Draw point
        ctx.fillStyle = '#e74c3c';
        ctx.beginPath();
        ctx.arc(x, y, 5, 0, Math.PI * 2);
        ctx.fill();
    });

    ctx.stroke();

    // Add labels
    ctx.fillStyle = '#2c3e50';
    ctx.font = '12px Arial';
    ctx.textAlign = 'center';

    // X-axis labels (show every 3rd label to avoid crowding)
    times.forEach((time, index) => {
        if (index % 3 === 0) {
            const x = padding + index * stepX;
            ctx.fillText(time, x, height - padding + 20);
        }
    });

    // Y-axis labels
    ctx.textAlign = 'right';
    for (let i = 0; i <= 4; i++) {
        const temp = minTemp + (i / 4) * tempRange;
        const y = height - padding - (i / 4) * (height - 2 * padding);
        ctx.fillText(`${temp.toFixed(1)}°`, padding - 10, y + 5);
    }
}

function showLoading() {
    const loading = document.getElementById('loading');
    loading.classList.remove('hidden');
}

function hideLoading() {
    const loading = document.getElementById('loading');
    loading.classList.add('hidden');
}

function hideResults() {
    const resultsSection = document.getElementById('results-section');
    resultsSection.classList.add('hidden');

    // Remove visualization if exists
    const vizContainer = document.querySelector('.weather-visualization');
    if (vizContainer) {
        vizContainer.remove();
    }
}

function showError(message) {
    const resultsSection = document.getElementById('results-section');
    resultsSection.classList.remove('hidden');

    const weatherSummary = document.getElementById('weather-summary');
    weatherSummary.classList.remove('hidden');
    weatherSummary.innerHTML = `<div class="error">Error: ${message}</div>`;
}
