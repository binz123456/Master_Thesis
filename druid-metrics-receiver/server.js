const express = require('express');
const http = require('http');
const socketIo = require('socket.io');

const app = express();
const server = http.createServer(app);
const io = socketIo(server); // Attach socket.io to the server

app.use(express.json());

// Define the metrics we want to extract
const metricsOfInterest = [
    // 'query/time',
    // 'query/bytes',
    // 'sqlQuery/time',
    // 'sqlQuery/planningTimeMs',
    // 'sqlQuery/bytes',
    // 'jvm/mem/used',
    // 'jvm/mem/max',
    'query/cpu/time',
    'sys/cpu',
    'sys/mem/used',
    'sys/mem/max',
];

app.post('/metrics', (req, res) => {
    
    // Extract only the metrics of interest
    const filteredMetrics = req.body.filter(metric => metricsOfInterest.includes(metric.metric));
    
    // Emit filtered metrics to all connected clients
    if (filteredMetrics.length !== 0) {
        let modifiedMetrics = filteredMetrics.map(metric => {
            // if (metric.metric === 'sqlQuery/time' || metric.metric === 'sqlQuery/planningTimeMs' || metric.metric === 'sqlQuery/bytes' || 'query/time' === metric.metric || 'query/bytes' === metric.metric || 'query/cpu/time' === metric.metric || 'jvm/mem/used' === metric.metric || 'jvm/mem/max' === metric.metric || 'sys/mem/used' === metric.metric || 'sys/mem/max' === metric.metric || 'sys/cpu' === metric.metric) {
            if ('query/cpu/time' === metric.metric || 'sys/cpu' === metric.metric || 'sys/mem/used' === metric.metric || 'sys/mem/max' === metric.metric) {
                return {
                    metric: metric.metric || 'unknown',
                    value: metric.value || 0,
                    dataSource: metric.dataSource || 'unknown',
                    service: metric.service || 'unknown',
                }
            } else {
                return metric;
            }
        });
        io.emit('new_metric', modifiedMetrics);
    }
    
    res.status(200).send('Metrics received');
});

app.use(express.static('public')); // Serve static files from the 'public' directory

const PORT = 3000;
server.listen(PORT, '0.0.0.0', () => {
    console.log(`Server running on port ${PORT}`);
});
