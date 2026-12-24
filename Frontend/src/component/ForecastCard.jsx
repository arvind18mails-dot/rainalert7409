function ForecastCard({ forecast }) {

    if (!forecast || !forecast.list) {
        return null;
    }

    return (

        <div className="forecast-section">

            <h2 style={{ textAlign: "center" }}>
                Next Forecast
            </h2>

            <div className="forecast-container">

                {forecast.list.slice(0, 5).map((item, index) => (

                    <div className="forecast-card" key={index}>

                        <h3>
                            {new Date(item.dt_txt).toLocaleDateString(
                                "en-IN",
                                {
                                    day: "numeric",
                                    month: "short"
                                }
                            )}
                        </h3>

                        <h4>
                            {new Date(item.dt_txt).toLocaleTimeString(
                                "en-IN",
                                {
                                    hour: "numeric",
                                    minute: "numeric",
                                    hour12: true
                                }
                            )}
                        </h4>

                        <p>🌡️ {item.main.temp}°C</p>

                        <p>☁️ {item.weather[0].description}</p>

                    </div>

                ))}

            </div>

        </div>

    );
}

export default ForecastCard;