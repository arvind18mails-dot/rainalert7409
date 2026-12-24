import { useState } from "react";
import axios from "axios";

function UserForm() {

    const [user, setUser] = useState({
        name: "",
        email: "",
        city: "",

        rain: true,
        thunderstorm: false,
        airQuality: false,
        temperature: false,
        humidity: false,
        wind: false
    });

    const handleChange = (e) => {

        const { name, value, type, checked } = e.target;

        setUser({
            ...user,
            [name]: type === "checkbox" ? checked : value
        });
    };

    const saveUser = async (e) => {

        e.preventDefault();

        if (user.name.trim() === "") {
            alert("Please enter your name");
            return;
        }

        if (user.email.trim() === "") {
            alert("Please enter your email");
            return;
        }

        if (user.city.trim() === "") {
            alert("Please enter your city");
            return;
        }

        try {

            const response = await axios.post(
                "http://127.0.0.1:5000/save-user",
                user
            );

            console.log(response.data);

            alert("Registration Successful!");

            setUser({
                name: "",
                email: "",
                city: "",

                rain: true,
                thunderstorm: false,
                airQuality: false,
                temperature: false,
                humidity: false,
                wind: false
            });

        } catch (error) {

            console.log(error);

            alert("Something went wrong");

        }

    };

    return (

        <div className="user-form">

            <h2>Weather Alert Registration</h2>

            <form onSubmit={saveUser}>

                <input
                    type="text"
                    name="name"
                    placeholder="Enter Name"
                    value={user.name}
                    onChange={handleChange}
                />

                <input
                    type="email"
                    name="email"
                    placeholder="Enter Email"
                    value={user.email}
                    onChange={handleChange}
                />

                <input
                    type="text"
                    name="city"
                    placeholder="Enter City"
                    value={user.city}
                    onChange={handleChange}
                />

                <h3>Select Alert Preferences</h3>

                <div className="alert-options">

                    <label>
                        <input
                            type="checkbox"
                            name="rain"
                            checked={user.rain}
                            onChange={handleChange}
                        />
                        🌧 Rain Alert
                    </label>

                    <br />

                    <label>
                        <input
                            type="checkbox"
                            name="thunderstorm"
                            checked={user.thunderstorm}
                            onChange={handleChange}
                        />
                        ⛈ Thunderstorm Alert
                    </label>

                    <br />

                    <label>
                        <input
                            type="checkbox"
                            name="airQuality"
                            checked={user.airQuality}
                            onChange={handleChange}
                        />
                        🌍 Air Quality Alert
                    </label>

                    <br />

                    <label>
                        <input
                            type="checkbox"
                            name="temperature"
                            checked={user.temperature}
                            onChange={handleChange}
                        />
                        🌡 High Temperature Alert
                    </label>

                    <br />

                    <label>
                        <input
                            type="checkbox"
                            name="humidity"
                            checked={user.humidity}
                            onChange={handleChange}
                        />
                        💧 High Humidity Alert
                    </label>

                    <br />

                    <label>
                        <input
                            type="checkbox"
                            name="wind"
                            checked={user.wind}
                            onChange={handleChange}
                        />
                        💨 High Wind Alert
                    </label>

                </div>

                <br />

                <button type="submit">
                    Save Preferences
                </button>

            </form>

        </div>

    );
}

export default UserForm;