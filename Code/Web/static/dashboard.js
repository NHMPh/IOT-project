const socket = io();
socket.on("connect", () => {
    alert("Connected to the server!");
});

// Initialize semicircular gauge charts
const charts = {};
document.addEventListener("DOMContentLoaded", () => {


    document.querySelectorAll("canvas").forEach(canvas => {

        console.log(`Initializing chart for sensor: ${canvas.id}`);
        charts[canvas.id] = new Chart(canvas.getContext("2d"), {

            type: "doughnut",
            data: {
                datasets: [{
                    data: [0, 100],
                    backgroundColor: ["#4CAF50", "#ddd"],
                    borderWidth: 1
                }]
            },
            options: {
                circumference: 180,  // Creates a semicircular gauge
                rotation: -90,  // Starts from bottom
                responsive: true,
                cutout: "60%",
                plugins: {
                    tooltip: { enabled: false },
                    legend: { display: false }
                }
            }
        });
    });


});
socket.on("update_gauge", (data) => {
    console.log(`Received data for sensor: ${data.sensor} with value: ${data.value}`);

    // Update numeric gauges as before
    const textElement = document.getElementById(`${data.sensor}/h3`);
    if (textElement) {
        textElement.innerText = data.value;
    }

    // Handle gesture sensor separately by updating the gesture-text span
    if (data.sensor.endsWith("gesture_sensor")) {
        console.log(`Gesture sensor detected: ${data.sensor} with value: ${data.value}`);
        // The gesture container id is data.sensor, the text span has -text suffix
        const gestureTextId = `${data.sensor}`;
        const gestureTextEl = document.getElementById(gestureTextId);
        if (gestureTextEl) {
            gestureTextEl.innerText = data.value || "No Gesture";
        }
        return; // done, no chart update needed
    }
    // Handle color sensor separately
    if (data.sensor.endsWith("color_sensor")) {
        console.log(`Color sensor detected: ${data.sensor} with value: ${data.value}`);
        const colorDiv = document.getElementById(`${data.sensor}/color`);
        const colorText = document.getElementById(`${data.sensor}/color-text`);
        if (colorDiv && colorText) {
            // Expect payload format: "R,G,B"
            const rgb = data.value.split(",").map(c => parseInt(c.trim()));
            if (rgb.length === 3 && rgb.every(c => !isNaN(c))) {
                colorDiv.style.backgroundColor = `rgb(${rgb[0]},${rgb[1]},${rgb[2]})`;
                colorText.innerText = `R:${rgb[0]} G:${rgb[1]} B:${rgb[2]}`;
            }
        }
        return; // done
    }
    // Update charts for other sensors
    document.querySelectorAll("canvas").forEach(canvas => {
        if (canvas.id === data.sensor) {
            let maxValue = 100;
            // Custom max for PIR motion (binary) and lightlevel
            if (data.sensor.endsWith("pir_motion") || data.sensor.endsWith("lightlevel")|| data.sensor.endsWith("sound_sensor")) {
                maxValue = 1;
            }
            if (charts[canvas.id]) {
                charts[canvas.id].data.datasets[0].data = [data.value, maxValue - data.value];
                charts[canvas.id].update();
            }
        }
    });
});


// Button Handlers (mocked)
// Hook up to buttons
function turnRelayOn(userName, deviceName) { sendAction(`/${userName}/${deviceName}/turn_light_on`); }
function turnRelayOff(userName, deviceName) { sendAction(`/${userName}/${deviceName}/turn_light_off`); }
function moveMotorForward(userName, deviceName) { sendAction(`/${userName}/${deviceName}/turn_motor_forward`); }
function moveMotorBackward(userName, deviceName) { sendAction(`/${userName}/${deviceName}/turn_motor_backward`); }
function moveStepMotorForward(userName, deviceName) { sendAction(`/${userName}/${deviceName}/step_motor_forward`); }
function moveStepMotorBackward(userName, deviceName) { sendAction(`/${userName}/${deviceName}/step_motor_backward`); }
function moveServoToAngle(userName, deviceName, angle) {
    sendAction(`/${userName}/${deviceName}/move_servo_to_angle/${angle}`);
}

function deleteDevice(deviceId) {
    fetch(`/delete_device/${deviceId}`, {
        method: 'POST'
    })
        .then(response => response.json())
        .then(data => {
            console.log(data);
            alert(`✔️ Device Deleted: ${data.message}`);
            location.reload(); // Reload to reflect changes
        })
        .catch(error => {
            console.error('Error:', error);
            alert("❌ Failed to delete device.");
        });
}
function sendAction(action) {
    fetch('/control', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ action: action })
    })
        .then(response => response.json())
        .then(data => {
            console.log(data);

        })
        .catch(error => {
            console.error('Error:', error);
            alert("❌ Failed to send action.");
        });
}
function addDevice(event) {
    event.preventDefault();

    const form = event.target;
    const formData = new FormData(form);

    const deviceName = formData.get('deviceName');
    let deviceType = formData.get('deviceType');
    const userid = formData.get('userid');
    if (deviceType === "temp_humidity") {
        deviceType = "temp_sensor";

        //Add two sensors
        fetch('/add_device', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ deviceName, deviceType, userid })
        })
            .then(res => res.json())
            .then(data => {
                console.log(data);
                alert(`✔️ Device Added: ${data.message}`);
                location.reload(); // or update UI dynamically
            })
            .catch(error => {
                console.error('Error:', error);
                alert("❌ Failed to add device.");
            });
        deviceType = "humidity_sensor";
        fetch('/add_device', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ deviceName, deviceType, userid })
        })
            .then(res => res.json())
            .then(data => {
                console.log(data);
                alert(`✔️ Device Added: ${data.message}`);
                location.reload(); // or update UI dynamically
            })
            .catch(error => {
                console.error('Error:', error);
                alert("❌ Failed to add device.");
            });

    } else {
        fetch('/add_device', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ deviceName, deviceType, userid })
        })
            .then(res => res.json())
            .then(data => {
                console.log(data);
                alert(`✔️ Device Added: ${data.message}`);
                location.reload(); // or update UI dynamically
            })
            .catch(error => {
                console.error('Error:', error);
                alert("❌ Failed to add device.");
            });
    }


}
async function showApexChart(event, id, device_id) {
    const sensorChartBlock = event.target.closest('.sensor-charts');
    const allCharts = sensorChartBlock.querySelectorAll('.apex-chart');
    const chartToShow = sensorChartBlock.querySelector(`#${CSS.escape(id)}`);

    // Check if the clicked chart is already visible
    const isCurrentlyVisible = chartToShow && chartToShow.style.display !== 'none';

    // Hide all charts first
    allCharts.forEach(chart => chart.style.display = 'none');

    // If it was visible, just hide it and stop
    if (isCurrentlyVisible) {
        return;
    }

    // Show the selected chart
    if (chartToShow) {
        chartToShow.style.display = 'block';
    }

    // Fetch and render chart data
    const dataArray = await fetchSensorData(device_id, id.split('/').pop());
    const xaxis = dataArray.map(data => data.x);
    const yaxis = dataArray.map(data => data.y);

    createApexLineChart(
        id,
        id.split('/').pop().replace(/_/g, ' ').replace(/^\w/, c => c.toUpperCase()),
        yaxis, // y-axis data
        xaxis  // x-axis labels
    );
}

function createApexLineChart(chartId, seriesLabel, dataArray, timeLabels) {
    const reversedY = [...dataArray].reverse();
    const reversedX = [...timeLabels].reverse();



    const options = {
        chart: {
            type: 'line',
            height: 300
        },
        series: [{
            name: seriesLabel,
            data: reversedY
        }],
        xaxis: {
            categories: reversedX,
            title: { text: "Time" }
        },
        yaxis: {
            title: { text: seriesLabel }
        },
        title: {
            text: `${seriesLabel} Trend`,
            align: 'left'
        }
    };

    const chart = new ApexCharts(document.querySelector(`#${CSS.escape(chartId)}`), options);
    chart.render();
}

function fetchSensorData(device_id, sensorType) {
    return fetch(`/sensor_data?device_id=${device_id}&sensor_type=${sensorType}`)
        .then(response => response.json())
        .then(data => {
            return data.map(item => ({
                x: item.x,
                y: item.y
            }));
        })
        .catch(error => {
            console.error('Error fetching sensor data:', error);
            return [];
        });
}