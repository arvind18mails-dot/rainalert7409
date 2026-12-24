function RainAlert({alert}){


if(!alert){

    return null;

}


return(

<div className="rain-alert">


{
alert.rain ?

<>

<h2>🌧️ Rain Alert</h2>

<p>
Rain expected at:
</p>

<p>
{alert.time}
</p>

<p>
{alert.message}
</p>

</>

:

<>

<h2>☀️ Weather Clear</h2>

<p>
{alert.message}
</p>

</>

}


</div>

)

}


export default RainAlert;