const express = require('express');
const app = express();
const http = require('http');
const server = http.createServer(app);
const { Server } = require("socket.io");
const io = new Server(server);
const path = require('path');
const axios = require('axios');
const CryptoJS = require('crypto-js');

app.use(express.static(__dirname));

app.get('/', (req, res) => res.sendFile(path.join(__dirname, 'index.html')));
app.get('/controller', (req, res) => res.sendFile(path.join(__dirname, 'controller.html')));
app.get('/rogue', (req, res) => res.sendFile(path.join(__dirname, 'rogue_controller.html')));

// --- 1. GAMER TAG GENERATOR ---
const adjectives = ["Shadow", "Silent", "Neon", "Cyber", "Iron", "Rogue", "Phantom", "Dark", "Ghost", "Viper", "Omega", "Prime"];
const nouns = ["Wolf", "Shark", "Falcon", "Spectre", "Storm", "Blade", "Hawk", "Raven", "Cobra", "Titan", "Ranger", "Sentinel"];

function generateGamerTag() {
    return adjectives[Math.floor(Math.random()*adjectives.length)] + "-" + nouns[Math.floor(Math.random()*nouns.length)] + "-" + Math.floor(Math.random()*99);
}

const droneRegistry = {}; 
// Store latest view from each drone
const latestEnvironmentData = {}; 
// Map drone socket IDs to controller socket IDs
const droneControllerMap = {}; 
const backendErrorThrottle = { quantum: 0, privacy: 0 };
const sonarThrottle = {};

function emitBackendError(source, error) {
    const now = Date.now();
    if (now - backendErrorThrottle[source] < 2000) return;
    backendErrorThrottle[source] = now;
    io.emit('backendError', {
        source,
        message: error && error.message ? error.message : 'Backend request failed'
    });
}

async function processSensorData(socketId, data) {
    const drone = droneRegistry[socketId];
    if (!drone || !data) return;

    drone.lastPayload = data;

    if (data.signature === 'FAKE_SIG_INVALID_CRYPTO') {
        if (!drone.hasAlerted) {
            drone.hasAlerted = true;
            console.log(`[AI DEFENSE] Rogue node detected. Flagging as compromised.`);
            io.emit('intrusionAlert', {
                id: socketId,
                message: `UNAUTHORIZED SIGNATURE: Dilithium verification failed for ${drone.name}.`
            });
        }
        io.emit('updateDrone', { id: socketId, name: drone.name, ...data, securityState: 'COMPROMISED' });
        return;
    }

    if (drone.security === 'COMPROMISED') {
        io.emit('updateDrone', { id: socketId, name: drone.name, ...data, securityState: 'COMPROMISED' });
        return;
    }

    let force = data.force_g === 50 ? 50 : 1.0;

    if (force === 50) {
        try {
            const aiResponse = await axios.post('http://127.0.0.1:5001/api/telemetry', {
                node_id: socketId,
                force_g: force,
                qber: 0.02,
                latency_ms: 25
            });

            if (aiResponse.data.action === 2 || aiResponse.data.action === 'ISOLATE') {
                drone.security = 'COMPROMISED';
                io.emit('intrusionAlert', {
                    id: socketId,
                    message: `MAYDAY / KINETIC STRIKE: Severe physical impact detected on ${drone.name}. Structural integrity compromised. Requesting immediate isolation and rescue.`
                });
            }
        } catch (error) {
            console.error("AI Layer offline during strike.");
        }
    }

    io.emit('updateDrone', { id: socketId, name: drone.name, ...data, securityState: drone.security });
}

// --- 2. QUANTUM LOOP ---
setInterval(() => {
    if (Object.keys(droneRegistry).length === 0) return;
    axios.get('http://127.0.0.1:5001/api/quantum-pulse')
        .then(res => {
            if (res.data.status === 'success') {
                io.emit('quantumPulse', {
                    chsh: parseFloat(res.data.chsh).toFixed(4),
                    fidelity: res.data.fidelity,
                    keyFragment: res.data.key_fragment
                });
            }
        }).catch(err => {
            emitBackendError('quantum', err);
        });
}, 1000); 

// --- 3. PRIVACY DATA SHARING LOOP ---
setInterval(() => {
    const droneIds = Object.keys(droneRegistry);
    if (droneIds.length === 0) return;

    const reporterId = droneIds[Math.floor(Math.random() * droneIds.length)];
    
    // Get the REAL sensor data from the 3D world (or default to 500m)
    const sensorInfo = latestEnvironmentData[reporterId] || { depth: 500, type: 'OCEAN' };
    
    // Add small noise to make it realistic
    const simulatedDepth = sensorInfo.depth + (Math.random() * 10 - 5); 

    axios.post('http://127.0.0.1:5001/api/data-sharing', {
        node_id: reporterId,
        sensor_value: simulatedDepth
    })
    .then(res => {
        if(res.data.status === 'success') {
            io.emit('privacyPulse', {
                reporter: droneRegistry[reporterId].name,
                ciphertext: res.data.encrypted_preview,
                average: res.data.decrypted_average,
                count: res.data.node_count
            });
        }
    }).catch(err => {
        emitBackendError('privacy', err);
    });

}, 2000);

io.on('connection', (socket) => {
    const clientType = socket.handshake.query.type;

    if (clientType === 'dashboard') {
        console.log(`>> DASHBOARD CONNECTED`);
        
        // Listen for Truth Data from the 3D Simulation
        socket.on('environmentData', (data) => {
            if (data.droneId && droneRegistry[data.droneId]) {
                latestEnvironmentData[data.droneId] = {
                    depth: data.depth,
                    type: data.type,
                    objectData: data.objectData,
                    detected: data.detected,
                    range: data.range,
                    threat: data.threat
                };

                if (data.detected && data.objectData && droneControllerMap[data.droneId]) {
                    const controllerSocket = droneControllerMap[data.droneId];
                    io.to(controllerSocket).emit('objectDetected', data);
                }

                if (data.detected && data.threat && data.objectData && data.objectData.type !== 'POISONED_DATA') {
                    const tKey = `threat_${data.droneId}_${data.objectData.type}`;
                    if (!sonarThrottle[tKey] || Date.now() - sonarThrottle[tKey] > 15000) {
                        sonarThrottle[tKey] = Date.now();
                        io.emit('sonarAlert', {
                            droneId: data.droneId,
                            type: data.objectData.type,
                            depth: data.depth,
                            range: data.range
                        });
                    }
                }
            }
        });

        socket.on('telemetryUpdate', async (data) => {
            if (!data || !data.id || !droneRegistry[data.id]) return;
            try {
                const aiResponse = await axios.post('http://127.0.0.1:5001/api/telemetry', {
                    node_id: data.id,
                    qber: data.qber,
                    latency_ms: data.latency_ms,
                    force_g: data.force_g
                });
                const action = aiResponse.data.action;
                if (action === 'ISOLATE') droneRegistry[data.id].security = 'COMPROMISED';
                const lastPayload = droneRegistry[data.id].lastPayload || {};
                io.emit('updateDrone', { id: data.id, name: droneRegistry[data.id].name, ...lastPayload, securityState: droneRegistry[data.id].security, aiAction: action });
            } catch (error) {
                emitBackendError('quantum', error);
            }
        });
        return; 
    }

    const name = generateGamerTag();
    const startTime = Date.now();
    const isRogue = socket.handshake.query.isRogue === 'true';

    droneRegistry[socket.id] = {
        name: name,
        lastBeta: 0,
        lastGamma: 0,
        lastTime: Date.now(),
        security: isRogue ? 'COMPROMISED' : 'SECURE',
        hasAlerted: false,
        quantumKey: null,
        lastPayload: null
    };
    droneControllerMap[socket.id] = socket.id; // Map drone to self as controller initially
    console.log(`>> NEW PILOT: ${name} (ID: ${socket.id})`);

    axios.get('http://127.0.0.1:5001/api/handshake')
        .then(res => {
            droneRegistry[socket.id].quantumKey = res.data.key;
            io.emit('securityStatus', { id: socket.id, status: res.data.status, key: res.data.key, name: name });
        }).catch(err=>{});

    socket.on('encryptedData', async (ciphertext) => {
        const drone = droneRegistry[socket.id];
        if (!drone || !drone.quantumKey) return;

        try {
            const bytes = CryptoJS.AES.decrypt(ciphertext, drone.quantumKey);
            const decryptedString = bytes.toString(CryptoJS.enc.Utf8);
            if (!decryptedString) throw new Error('Decryption output is empty.');

            const data = JSON.parse(decryptedString);
            console.log(`[DECRYPTED] Telemetry from ${drone.name} processed successfully.`);
            await processSensorData(socket.id, data);
        } catch (error) {
            // DECRYPTION FAILURE (Triggers on Rogue Node)
            if (!drone.hasAlerted) {
                drone.hasAlerted = true;
                drone.security = 'COMPROMISED';
                console.log(`[SECURITY BREACH] Decryption failed for node ${socket.id}. Invalid Quantum Key.`);
                
                io.emit('intrusionAlert', {
                    id: socket.id,
                    message: `UNIDENTIFIED SIGNAL: Unknown entity attempting to inject telemetry without a valid Quantum Key. Traffic rejected.`
                });
                
                io.emit('updateDrone', { id: socket.id, name: drone.name, securityState: 'COMPROMISED' });
            }
        }
    });

    socket.on('sensorData', async (data) => {
        await processSensorData(socket.id, data);
    });

    socket.on('restoreDrone', (targetId) => {
        if (droneRegistry[targetId]) {
            console.log(`[NCC] Restoring drone ${targetId} to SECURE.`);
            droneRegistry[targetId].security = 'SECURE';
            io.emit('updateDrone', { id: targetId, name: droneRegistry[targetId].name, securityState: 'SECURE' });
        }
    });

    socket.on('droneTelemetry', (data) => {
        if (!data) return;

        const targetId = data.id || socket.id;
        const droneName = data.name || (droneRegistry[socket.id] ? droneRegistry[socket.id].name : targetId);

        if (data.signature === "FAKE_SIG_INVALID_CRYPTO") {
            io.emit('intrusionAlert', {
                id: targetId,
                message: `WARNING: INVALID POST-QUANTUM SIGNATURE DETECTED FROM NODE ${targetId}. REQUESTING PROTOCOL OMEGA.`
            });
            data.securityState = 'COMPROMISED';
            if (droneRegistry[socket.id]) droneRegistry[socket.id].security = 'COMPROMISED';
        }

        io.emit('updateDrone', { id: targetId, name: droneName, ...data });
    });

    socket.on('executeOmega', (targetId) => {
        if (!targetId) return;
        console.log(`[PROTOCOL OMEGA] Executing strike on ${targetId}`);
        io.emit('killSwitch', targetId);
    });

    socket.on('disconnect', () => {
        if(droneRegistry[socket.id]) {
            console.log(`>> PILOT LOST: ${droneRegistry[socket.id].name}`);
            delete droneRegistry[socket.id];
            delete latestEnvironmentData[socket.id];
            delete droneControllerMap[socket.id];
            io.emit('removeDrone', socket.id);
        }
    });
});

server.listen(3000, () => console.log('>> COMMAND CENTER READY: http://localhost:3000'));