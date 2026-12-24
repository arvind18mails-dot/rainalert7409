import { useState } from "react";
import "./App.css";

import SearchBox from "./component/SearchBox";
import WeatherCard from "./component/WeatherCard";
import ForecastCard from "./component/ForecastCard";
import RainAlert from "./component/RainAlert";
import UserForm from "./component/UserForm";

function App() {

  const [weather, setWeather] = useState(null);

  return (
    <div className="app">

      <header>
        <h1>🌧️ Rain Alert</h1>
      </header>

      <div className="search-container">
        <SearchBox setWeather={setWeather} />
      </div>

      <div className="weather-container">

        {/* Weather Card */}
        <WeatherCard weather={weather} />

        {/* Forecast */}
        {weather?.forecast && (
          <ForecastCard forecast={weather.forecast} />
        )}

        {/* Rain Alert */}
        {weather?.rainAlert && (
          <RainAlert alert={weather.rainAlert} />
        )}

      </div>

      {/* User Form */}
      <UserForm />

    </div>
  );
}

export default App;