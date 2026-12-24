import { getWeather, getForecast } from "../Services/weatherApi";
import { useState } from "react";

function SearchBox({ setWeather }) {

    const [city, setCity] = useState("");

    const searchWeather = async () => {

        if (city.trim() === "") {
            alert("Please enter a city name.");
            return;
        }

        try {

            const weatherResponse = await getWeather(city);
            const forecastResponse = await getForecast(city);

            setWeather({
                current: weatherResponse.data,
                forecast: forecastResponse.data
            });

        } catch (error) {

            console.error(error);

            alert("City not found or server is not running.");

        }

    };

    return (
        <div className="search-box">

            <input
                type="text"
                placeholder="Enter City"
                value={city}
                onChange={(e) => setCity(e.target.value)}
            />

            <button onClick={searchWeather}>
                Search
            </button>

        </div>
    );
}

export default SearchBox;