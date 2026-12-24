import axios from "axios";

const weatherApi = axios.create({
    baseURL: "http://127.0.0.1:5000"
});

export const getWeather = (city) => {
    return weatherApi.get("/weather", {
        params: {
            city: city
        }
    });
};

export const getForecast = (city) => {
    return weatherApi.get("/forecast", {
        params: {
            city: city
        }
    });
};