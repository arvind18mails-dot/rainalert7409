function WeatherCard({ weather }) {

    if (!weather || !weather.current) {
        return <h2>Search city weather</h2>;
    }

    const current = weather.current;

    return (
        <div className="weather-card">

            <h2>{current.name}</h2>

            <h1>
                Temperature: {current.main.temp}°C
            </h1>

            <p>Humidity: {current.main.humidity}%</p>

            <p>Condition: {current.weather[0].description}</p>

            <p>Wind Speed: {current.wind.speed} m/s</p>

        </div>
    );
}

export default WeatherCard;