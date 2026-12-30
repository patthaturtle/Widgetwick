import QtQuick
import Quickshell
import Quickshell.Io
import shell.services as Svc

Item {
    id: root

    property real currentTempC: Svc.Weather.current ? Number(Svc.Weather.current.temp) : 1.0
    property string currentTemp: Svc.Weather.current ? (Math.round(Svc.Weather.current.temp) + "°C") : (Math.round(currentTempC) + "°C")
    property string currentCondition: Svc.Weather.current ? (Svc.Weather.current.condition || "Clear") : "Overcast"
    property string forecast2hCondition: "Overcast"
    property string forecast2hTemp: "1°C"
    property bool isRaining: false
    property bool liveSnowing: false
    property bool isCloudy: false
    property bool forceSnow: false
    readonly property bool isSnowing: root.forceSnow || root.liveSnowing
    readonly property bool hasGroundSnow: root.isSnowing || root.currentTempC <= 0.0

    // Forecast offset slider state: 0 = current time, 1..8 = +1h..+8h into the future
    property int forecastOffsetHours: 0
    property var hourlyForecast: []
    property int activePrecipProb: 0
    property string activeForecastTimeLabel: "Now"

    // Real astronomical moon phase + daily sunrise/sunset for Imladris Glade Observatory & Mirror Pool
    property string sunriseTime: "07:45"
    property string sunsetTime: "16:05"
    property real latitude: 52.52
    property real longitude: 13.41
    property string moonPhaseName: "Waxing Gibbous"
    property string moonGlyph: "🌔"
    property int moonIllumination: 50
    property real moonFactor: 0.50
    property bool isFullMoon: false

    readonly property string celestialSummary: moonPhaseName + " (" + moonIllumination + "% lit) · Sunrise " + sunriseTime + " · Sunset " + sunsetTime

    function decodeWmo(code) {
        var c = Number(code);
        if ((c >= 71 && c <= 77) || c === 85 || c === 86) {
            return { condition: "Snow", glyph: "❄", isRaining: false, isSnowing: true, isCloudy: true };
        }
        if (c >= 95 && c <= 99) {
            return { condition: "Storm", glyph: "⛈", isRaining: true, isSnowing: false, isCloudy: true };
        }
        if ((c >= 51 && c <= 67) || (c >= 80 && c <= 82)) {
            return { condition: "Rain", glyph: "🌧", isRaining: true, isSnowing: false, isCloudy: true };
        }
        if (c === 45 || c === 48) {
            return { condition: "Foggy", glyph: "🌫", isRaining: false, isSnowing: false, isCloudy: true };
        }
        if (c === 3) {
            return { condition: "Overcast", glyph: "☁", isRaining: false, isSnowing: false, isCloudy: true };
        }
        if (c === 1 || c === 2) {
            return { condition: "Cloudy", glyph: "⛅", isRaining: false, isSnowing: false, isCloudy: true };
        }
        return { condition: "Clear", glyph: "☀️", isRaining: false, isSnowing: false, isCloudy: false };
    }

    function _fallbackTimeLabel(offsetHours) {
        var d = new Date(Date.now() + offsetHours * 3600000);
        var hh = d.getHours();
        return (hh < 10 ? "0" : "") + hh + ":00";
    }

    function setForecastOffset(hours) {
        var clamped = Math.max(0, Math.min(8, Math.round(Number(hours) || 0)));
        if (root.forecastOffsetHours !== clamped) {
            root.forecastOffsetHours = clamped;
        } else {
            root.applyForecastOffset();
        }
    }

    function applyForecastOffset() {
        var idx = Math.max(0, Math.min(8, root.forecastOffsetHours));
        if (root.hourlyForecast && root.hourlyForecast.length > 0) {
            var slot = root.hourlyForecast[Math.min(idx, root.hourlyForecast.length - 1)];
            if (slot) {
                root.currentTempC = slot.tempC;
                root.currentTemp = slot.tempStr;
                root.currentCondition = slot.condition;
                root.isRaining = slot.isRaining;
                root.liveSnowing = slot.isSnowing;
                root.isCloudy = slot.isCloudy;
                root.activePrecipProb = slot.precipProb;
                root.activeForecastTimeLabel = (idx === 0) ? "Now" : ("+" + idx + "h · " + slot.timeLabel);
                return;
            }
        }
        root.activeForecastTimeLabel = (idx === 0) ? "Now" : ("+" + idx + "h · " + _fallbackTimeLabel(idx));
        root.syncFromConditionText();
    }

    onForecastOffsetHoursChanged: applyForecastOffset()

    function updateMoonPhase() {
        // Exact synodic lunar cycle (29.53058867 days) referenced from 2000-01-06 18:14 UTC New Moon
        var synodic = 29.53058867;
        var refMs = Date.UTC(2000, 0, 6, 18, 14, 0);
        var daysSince = (Date.now() - refMs) / 86400000.0;
        var age = ((daysSince % synodic) + synodic) % synodic;
        var phase = age / synodic; // 0.0=New, 0.25=FirstQ, 0.5=Full, 0.75=LastQ
        var illum = (1.0 - Math.cos(phase * 2.0 * Math.PI)) * 0.5;

        root.moonFactor = illum;
        root.moonIllumination = Math.round(illum * 100);
        root.isFullMoon = (root.moonIllumination >= 94);

        if (phase < 0.03 || phase >= 0.97) { root.moonPhaseName = "New Moon"; root.moonGlyph = "🌑"; }
        else if (phase < 0.22) { root.moonPhaseName = "Waxing Crescent"; root.moonGlyph = "🌒"; }
        else if (phase < 0.28) { root.moonPhaseName = "First Quarter"; root.moonGlyph = "🌓"; }
        else if (phase < 0.47) { root.moonPhaseName = "Waxing Gibbous"; root.moonGlyph = "🌔"; }
        else if (phase < 0.53) { root.moonPhaseName = "Full Moon"; root.moonGlyph = "🌕"; }
        else if (phase < 0.72) { root.moonPhaseName = "Waning Gibbous"; root.moonGlyph = "🌖"; }
        else if (phase < 0.78) { root.moonPhaseName = "Last Quarter"; root.moonGlyph = "🌗"; }
        else { root.moonPhaseName = "Waning Crescent"; root.moonGlyph = "🌘"; }
    }

    readonly property string weatherGlyph: {
        if (root.isSnowing) return "❄";
        if (root.currentCondition === "Storm") return "⛈";
        if (root.isRaining) return "🌧";
        if (root.currentCondition === "Foggy") return "🌫";
        if (root.currentCondition.indexOf("Overcast") >= 0) return "☁";
        if (root.currentCondition.indexOf("Cloud") >= 0) return "⛅";
        return "☀️";
    }

    readonly property string weatherBadge: {
        var suffix = root.forecastOffsetHours > 0 ? (" · +" + root.forecastOffsetHours + "h") : "";
        return root.weatherGlyph + " " + root.currentTemp + suffix;
    }

    function syncFromConditionText() {
        if (root.hourlyForecast && root.hourlyForecast.length > 0) return;
        var cond = (root.currentCondition || "").toLowerCase();
        if (cond.indexOf("snow") >= 0 || cond.indexOf("sleet") >= 0 || cond.indexOf("blizzard") >= 0) {
            root.liveSnowing = true;
            root.isRaining = false;
            root.isCloudy = true;
        } else if (cond.indexOf("rain") >= 0 || cond.indexOf("drizzle") >= 0 || cond.indexOf("shower") >= 0 || cond.indexOf("storm") >= 0) {
            root.isRaining = true;
            root.liveSnowing = false;
            root.isCloudy = true;
        } else if (cond.indexOf("cloud") >= 0 || cond.indexOf("overcast") >= 0 || cond.indexOf("fog") >= 0) {
            root.isRaining = false;
            root.liveSnowing = false;
            root.isCloudy = true;
        } else {
            root.isRaining = false;
            root.liveSnowing = false;
            root.isCloudy = false;
        }
    }

    onCurrentConditionChanged: syncFromConditionText()

    Process {
        id: openMeteoProcess
        command: [
            "curl", "-s", "--max-time", "6",
            "https://api.open-meteo.com/v1/forecast?latitude=" + root.latitude + "&longitude=" + root.longitude + "&hourly=temperature_2m,precipitation_probability,weather_code&daily=sunrise,sunset&timezone=auto&forecast_hours=10"
        ]
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    var data = JSON.parse(text);
                    if (data && data.daily && data.daily.sunrise && data.daily.sunset && data.daily.sunrise.length > 0) {
                        var sr = String(data.daily.sunrise[0]);
                        var ss = String(data.daily.sunset[0]);
                        if (sr.indexOf("T") >= 0) root.sunriseTime = sr.split("T")[1].slice(0, 5);
                        if (ss.indexOf("T") >= 0) root.sunsetTime = ss.split("T")[1].slice(0, 5);
                    }
                    if (data && data.hourly && data.hourly.temperature_2m && data.hourly.weather_code && data.hourly.weather_code.length >= 1) {
                        var temps = data.hourly.temperature_2m;
                        var codes = data.hourly.weather_code;
                        var probs = data.hourly.precipitation_probability || [];
                        var times = data.hourly.time || [];
                        var count = Math.min(9, temps.length, codes.length);
                        var slots = [];

                        for (var i = 0; i < count; i++) {
                            var tVal = Number(temps[i]);
                            if (isNaN(tVal)) tVal = root.currentTempC;
                            var decoded = root.decodeWmo(codes[i]);
                            var tLabel = root._fallbackTimeLabel(i);
                            if (i < times.length && String(times[i]).indexOf("T") >= 0) {
                                tLabel = String(times[i]).split("T")[1].slice(0, 5);
                            }
                            var pProb = (i < probs.length && !isNaN(Number(probs[i]))) ? Math.round(Number(probs[i])) : 0;
                            slots.push({
                                offset: i,
                                timeLabel: tLabel,
                                tempC: tVal,
                                tempStr: Math.round(tVal) + "°C",
                                precipProb: pProb,
                                weatherCode: Number(codes[i]),
                                condition: decoded.condition,
                                glyph: decoded.glyph,
                                isRaining: decoded.isRaining,
                                isSnowing: decoded.isSnowing,
                                isCloudy: decoded.isCloudy
                            });
                        }

                        root.hourlyForecast = slots;

                        if (slots.length >= 3) {
                            root.forecast2hTemp = slots[2].tempStr;
                            root.forecast2hCondition = slots[2].condition;
                        }
                        root.applyForecastOffset();
                    }
                } catch (e) {
                    console.log("VillageWeatherService: Open-Meteo fallback");
                    root.syncFromConditionText();
                }
            }
        }
    }

    function refreshWeather() {
        root.updateMoonPhase();
        openMeteoProcess.running = true;
    }

    Timer {
        interval: 15 * 60 * 1000 // Refresh weather & moon phase every 15 minutes
        running: true
        repeat: true
        onTriggered: root.refreshWeather()
    }

    Component.onCompleted: root.refreshWeather()
}
