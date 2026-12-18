
const temperatureElement = document.getElementById("weatherTemperature");
const conditionElement = document.getElementById("weatherCondition");
const locationElement = document.getElementById("weatherLocation");
const iconElement = document.getElementById("weatherIcon");

function getWeatherDescription(code) {
    const conditions = {
        0: ["Clear sky", "☀️"],
        1: ["Mainly clear", "🌤️"],
        2: ["Partly cloudy", "⛅"],
        3: ["Cloudy", "☁️"],
        45: ["Foggy", "🌫️"],
        48: ["Foggy", "🌫️"],
        51: ["Light drizzle", "🌦️"],
        53: ["Drizzle", "🌦️"],
        55: ["Heavy drizzle", "🌧️"],
        61: ["Light rain", "🌦️"],
        63: ["Rain", "🌧️"],
        65: ["Heavy rain", "🌧️"],
        80: ["Rain showers", "🌦️"],
        81: ["Rain showers", "🌧️"],
        82: ["Heavy showers", "⛈️"],
        95: ["Thunderstorm", "⛈️"]
    };

    return conditions[code] || ["Current weather", "🌤️"];
}

async function loadWeather(latitude, longitude) {
    try {
        const url = `https://api.open-meteo.com/v1/forecast?latitude=${latitude}&longitude=${longitude}&current=temperature_2m,weather_code&temperature_unit=celsius`;

        const response = await fetch(url);
        if (!response.ok) throw new Error("Weather unavailable");

        const data = await response.json();

        const temperature = Math.round(data.current.temperature_2m);
        const [description, icon] = getWeatherDescription(
            data.current.weather_code
        );

        temperatureElement.textContent = `${temperature}°C`;
        conditionElement.textContent = description;
        iconElement.textContent = icon;

        // Get a readable location name from coordinates
        const placeResponse = await fetch(
            `https://nominatim.openstreetmap.org/reverse?format=jsonv2&lat=${latitude}&lon=${longitude}`
        );

        if (placeResponse.ok) {
            const placeData = await placeResponse.json();
            const address = placeData.address || {};

            locationElement.textContent =
                address.village ||
                address.town ||
                address.city ||
                address.county ||
                "Current location";
        } else {
            locationElement.textContent = "Current location";
        }

    } catch (error) {
        conditionElement.textContent = "Weather unavailable";
        locationElement.textContent = "Please try again later";
    }
}

function getCurrentWeather() {
    if (!navigator.geolocation) {
        conditionElement.textContent = "Location not supported";
        return;
    }

    navigator.geolocation.getCurrentPosition(
        (position) => {
            loadWeather(
                position.coords.latitude,
                position.coords.longitude
            );
        },
        () => {
            conditionElement.textContent = "Location permission needed";
            locationElement.textContent = "Enable location access";
        },
        {
            enableHighAccuracy: false,
            timeout: 15000,
            maximumAge: 600000
        }
    );
}

getCurrentWeather();

// Refresh every 10 minutes
setInterval(getCurrentWeather, 10 * 60 * 1000);
