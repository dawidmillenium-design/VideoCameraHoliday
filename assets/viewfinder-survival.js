// --- GAME DATA ---
const DESTINATIONS = [
    { id: 'bangkok', name: 'Bangkok Night Market', env: 'Hot & Crowded', heatMod: 1.5, coldMod: 1.0, wind: 0.2, color: '#ff6b6b', particle: 'neon' },
    { id: 'santorini', name: 'Santorini Cliff Sunset', env: 'Windy & Bright', heatMod: 1.0, coldMod: 1.0, wind: 0.8, color: '#4ecdc4', particle: 'wind' },
    { id: 'alps', name: 'Swiss Alps Ski Slope', env: 'Freezing & Bright', heatMod: 0.5, coldMod: 2.5, wind: 0.5, color: '#f7f7f7', particle: 'snow' },
    { id: 'maldives', name: 'Maldives Reef', env: 'Underwater', heatMod: 0.0, coldMod: 1.2, wind: 0.0, color: '#00b4d8', particle: 'bubble' },
    { id: 'tokyo', name: 'Tokyo Shibuya Crossing', env: 'Fast & Low Light', heatMod: 1.2, coldMod: 1.0, wind: 0.1, color: '#ff006e', particle: 'neon' },
    { id: 'patagonia', name: 'Patagonia Winds', env: 'Extreme Wind & Cold', heatMod: 0.8, coldMod: 2.0, wind: 1.0, color: '#90be6d', particle: 'wind' },
    { id: 'reykjavik', name: 'Reykjavik Aurora', env: 'Freezing & Dark', heatMod: 0.2, coldMod: 2.2, wind: 0.3, color: '#4361ee', particle: 'snow' },
    { id: 'bali', name: 'Bali Rice Terraces', env: 'Humid & Sunny', heatMod: 1.8, coldMod: 1.0, wind: 0.2, color: '#2a9d8f', particle: 'leaf' },
    { id: 'dubai', name: 'Dubai Desert Safari', env: 'Extreme Heat & Sand', heatMod: 2.5, coldMod: 1.0, wind: 0.4, color: '#e9c46a', particle: 'sand' },
    { id: 'newyork', name: 'NYC Street Night', env: 'Urban & Fast', heatMod: 1.0, coldMod: 1.2, wind: 0.3, color: '#8338ec', particle: 'neon' }
];

const CAMERAS = [
    { id: 'pocket3', name: 'DJI Osmo Pocket 3', battery: 100, heatRes: 0.8, stability: 0.9, tip: "This simulated profile favors stability; release Record when the heat meter rises." },
    { id: 'gopro13', name: 'GoPro Hero 13', battery: 120, heatRes: 1.2, stability: 0.85, tip: "This simulated profile starts with more battery units; monitor your remaining battery." },
    { id: 'sonyzv1', name: 'Sony ZV-1 II', battery: 90, heatRes: 0.6, stability: 0.4, tip: "This simulated profile has lower base stability; use Stabilize in windy scenes." },
    { id: 'insta360x4', name: 'Insta360 X4', battery: 100, heatRes: 0.9, stability: 0.95, tip: "This simulated profile has higher base stability; watch the heat meter while recording." }
];

// The numerical values above are deliberately fictional game parameters.
const $ = id => document.getElementById(id);
const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
const game = $('game-screen');
const wrapper = $('game-wrapper');
const controls = {
    record: { button: $('record-btn'), key: 'r', field: 'isRecording', pointers: new Set(), keys: new Set(), toggled: false },
    stabilize: { button: $('stabilize-btn'), key: 's', field: 'isStabilizing', pointers: new Set(), keys: new Set(), toggled: false }
};

let state = {
    screen: 'menu', dest: null, cam: null, battery: 100, heat: 0, maxHeat: 0,
    stability: 100, progress: 0, isRecording: false, isStabilizing: false,
    gameOver: false, won: false, paused: false, lastTime: 0, lastMilestone: 0, warnings: { battery: false, heat: false, stability: false }
};
let frameId = 0;

function isActive() {
    return state.screen === 'game' && !state.gameOver && !state.paused;
}
function toggleMode() { return $('toggle-mode').checked; }
function setStatus(text) {
    if ($('game-status').textContent !== text) $('game-status').textContent = text;
}
function updateControlsStatus() {
    if (state.paused) return;
    const text = state.isRecording
        ? (state.isStabilizing ? 'Recording and stabilizing.' : 'Recording.')
        : (state.isStabilizing ? 'Stabilizing. Not recording.' : 'Ready to record. Not stabilizing.');
    setStatus(text);
}
function syncControls() {
    for (const control of Object.values(controls)) {
        const on = isActive() && (control.toggled || control.pointers.size > 0 || control.keys.size > 0);
        state[control.field] = on;
        control.button.setAttribute('aria-pressed', String(on));
    }
    $('rec-indicator').hidden = !state.isRecording;
    updateControlsStatus();
}
function releaseAll() {
    for (const control of Object.values(controls)) {
        const ids = [...control.pointers];
        control.pointers.clear();
        control.keys.clear();
        control.toggled = false;
        for (const id of ids) {
            try {
                if (control.button.hasPointerCapture(id)) control.button.releasePointerCapture(id);
            } catch (_) { /* capture may already have ended */ }
        }
    }
    syncControls();
}
function releasePointer(control, event) {
    if (control.pointers.delete(event.pointerId)) syncControls();
}
function pressToggle(control) {
    if (!isActive()) return;
    control.toggled = !control.toggled;
    syncControls();
}
for (const control of Object.values(controls)) {
    const b = control.button;
    b.addEventListener('pointerdown', event => {
        if (toggleMode() || !isActive() || event.button !== 0) return;
        control.pointers.add(event.pointerId);
        try { b.setPointerCapture(event.pointerId); } catch (_) { /* document up/cancel fallback */ }
        syncControls();
    });
    for (const name of ['pointerup','pointercancel','lostpointercapture']) {
        b.addEventListener(name, event => releasePointer(control, event));
    }
    for (const name of ['pointerup','pointercancel']) {
        document.addEventListener(name, event => releasePointer(control, event));
    }
    b.addEventListener('contextmenu', event => {
        if (!toggleMode() && control.pointers.size) event.preventDefault();
    });
    b.addEventListener('keydown', event => {
        if (toggleMode() || ![' ','Enter'].includes(event.key) || !isActive()) return;
        event.preventDefault();
        if (!event.repeat) {
            control.keys.add('button:' + event.key);
            syncControls();
        }
    });
    b.addEventListener('keyup', event => {
        if (toggleMode() || ![' ','Enter'].includes(event.key)) return;
        event.preventDefault();
        control.keys.delete('button:' + event.key);
        syncControls();
    });
    b.addEventListener('blur', () => {
        for (const key of [...control.keys]) if (key.startsWith('button:')) control.keys.delete(key);
        syncControls();
    });
    b.addEventListener('click', event => {
        // Native click works for toggle mode and synthesized assistive-tech
        // activation. Physical hold-mode pointer clicks must not toggle.
        if (toggleMode() || event.detail === 0) pressToggle(control);
    });
}
document.addEventListener('keydown', event => {
    if (!game.contains(document.activeElement) || event.altKey || event.ctrlKey || event.metaKey) return;
    const key = event.key.toLowerCase();
    if (event.key === 'Escape' && state.screen === 'game' && !event.repeat &&
        $('siteDrawer').getAttribute('aria-hidden') === 'true') {
        event.preventDefault();
        setPaused(!state.paused);
        return;
    }
    if (!isActive()) return;
    const control = Object.values(controls).find(c => c.key === key);
    if (!control) return;
    event.preventDefault();
    if (event.repeat) return;
    if (toggleMode()) pressToggle(control);
    else {
        control.keys.add('shortcut:' + key);
        syncControls();
    }
});
document.addEventListener('keyup', event => {
    const key = event.key.toLowerCase();
    const control = Object.values(controls).find(c => c.key === key);
    if (control?.keys.delete('shortcut:' + key)) syncControls();
    // Keyup may arrive after focus moved from the original control.
    if ([' ','Enter'].includes(event.key)) for (const c of Object.values(controls)) {
        if (c.keys.delete('button:' + event.key)) syncControls();
    }
});
function pauseOnExit() { if (state.screen === 'game' && !state.paused && !state.gameOver) setPaused(true); }
window.addEventListener('blur', pauseOnExit);
document.addEventListener('visibilitychange', () => { if (document.hidden) pauseOnExit(); });
game.addEventListener('focusout', event => {
    if (event.relatedTarget) {
        if (!game.contains(event.relatedTarget)) pauseOnExit();
    } else {
        setTimeout(() => { if (!game.contains(document.activeElement)) pauseOnExit(); }, 0);
    }
});

function showScreen(id) {
    if (state.screen === 'game' && id !== 'game-screen') {
        cancelAnimationFrame(frameId);
        releaseAll();
    }
    for (const screen of wrapper.querySelectorAll('.screen')) screen.hidden = screen.id !== id;
    state.screen = id.replace('-screen', '');
    if (id === 'setup-screen') renderSetup();
    $(id).querySelector('h2').focus();
}
function renderSetup() {
    $('destinations-grid').innerHTML = DESTINATIONS.map(d => `
        <label class="setup-item">
            <input type="radio" name="destination" value="${d.id}" ${state.dest?.id === d.id ? 'checked' : ''}>
            <span><strong>${d.name}</strong><small>${d.env}</small></span>
        </label>
    `).join('');
    $('cameras-grid').innerHTML = CAMERAS.map(c => `
        <label class="setup-item">
            <input type="radio" name="camera" value="${c.id}" ${state.cam?.id === c.id ? 'checked' : ''}>
            <span><strong>${c.name}</strong><small>Battery: ${c.battery} units · Heat resistance: ${c.heatRes}× · Base stability: ${Math.round(c.stability*100)}%</small></span>
        </label>
    `).join('');
    $('start-btn').disabled = !(state.dest && state.cam);
}
$('setup-screen').addEventListener('change', event => {
    if (event.target.name === 'destination') state.dest = DESTINATIONS.find(d => d.id === event.target.value);
    if (event.target.name === 'camera') state.cam = CAMERAS.find(c => c.id === event.target.value);
    $('start-btn').disabled = !(state.dest && state.cam);
});
$('new-shoot-btn').addEventListener('click', () => showScreen('setup-screen'));
$('back-btn').addEventListener('click', () => showScreen('menu-screen'));
$('start-btn').addEventListener('click', startGame);
$('another-shoot-btn').addEventListener('click', () => showScreen('setup-screen'));
$('restart-btn').addEventListener('click', () => showScreen('setup-screen'));
$('pause-btn').addEventListener('click', () => setPaused(!state.paused));

function startGame() {
    if (!state.cam || !state.dest) return;
    cancelAnimationFrame(frameId);
    Object.assign(state, { battery: state.cam.battery, heat: 0, maxHeat: 0, stability: 100, progress: 0,
        isRecording: false, isStabilizing: false, gameOver: false, won: false, paused: false, lastMilestone: 0, warnings: { battery: false, heat: false, stability: false } });
    $('location-overlay').textContent = state.dest.name;
    $('game-heading').textContent = 'Your shoot: ' + state.dest.name;
    $('viewfinder-container').classList.remove('glitch-active');
    $('pause-btn').textContent = 'Pause';
    $('game-milestones').textContent = '';
    $('game-alerts').textContent = '';
    $('game-instructions').textContent = toggleMode()
        ? 'Press Record or Stabilize once to start and again to stop. With focus in the game, R and S also toggle their controls. Pause whenever you need a break.'
        : 'Hold Record or Stabilize with a pointer, or focus a button and hold Space/Enter. With focus in the game, hold R to record and S to stabilize, even together. Release to stop. Pause whenever you need a break.';
    showScreen('game-screen');
    releaseAll();
    resizeCanvas();
    updateHUD();
    updateEffects();
    renderCanvas();
    state.lastTime = performance.now();
    frameId = requestAnimationFrame(gameLoop);
}
function setPaused(paused) {
    if (state.screen !== 'game' || state.gameOver || paused === state.paused) return;
    state.paused = paused;
    releaseAll();
    cancelAnimationFrame(frameId);
    $('pause-btn').textContent = paused ? 'Resume' : 'Pause';
    if (paused) setStatus('Paused. Battery, heat and progress are frozen. Resume when ready.');
    else {
        updateControlsStatus();
        state.lastTime = performance.now();
        frameId = requestAnimationFrame(gameLoop);
    }
}
function gameLoop(timestamp) {
    if (!isActive()) return;
    const dt = Math.max(0, Math.min(0.2, (timestamp - state.lastTime) / 1000));
    state.lastTime = timestamp;
    updatePhysics(dt);
    renderCanvas();
    updateHUD();
    updateEffects();
    if (!state.gameOver && !state.won) frameId = requestAnimationFrame(gameLoop);
    else endGame();
}
function updatePhysics(dt) {
    const d = state.dest, c = state.cam;

    let drain = state.isRecording ? 2.5 : 0.5;
    drain *= d.coldMod;
    state.battery = Math.max(0, state.battery - drain * dt);

    if (state.isRecording) {
        let heatGen = 1.5 * (1 / c.heatRes);
        heatGen *= d.heatMod;
        state.heat = Math.min(100, state.heat + heatGen * dt);
    } else {
        state.heat = Math.max(0, state.heat - 3 * dt);
    }

    state.maxHeat = Math.max(state.maxHeat, state.heat);
    let targetStability = c.stability * 100;
    if (state.isStabilizing) targetStability = Math.min(100, targetStability + 30);
    targetStability -= (d.wind * 40);
    targetStability = Math.max(0, Math.min(100, targetStability));
    state.stability += (targetStability - state.stability) * 2 * dt;

    if (state.isRecording && state.stability > 20 && state.heat < 95) {
        state.progress = Math.min(100, state.progress + 5 * (state.stability / 100) * dt);
    }

    if (state.battery <= 0 || state.heat >= 100) { state.gameOver = true; state.won = false; }
    if (state.progress >= 100) { state.won = true; state.gameOver = true; }
}

function batteryPercent() { return state.cam ? state.battery / state.cam.battery * 100 : 100; }
function updateHUD() {
    const readings = { battery: batteryPercent(), heat: state.heat, stability: state.stability, progress: state.progress };
    for (const [key, value] of Object.entries(readings)) {
        const percent = Math.max(0, Math.min(100, Math.round(value)));
        $(key + '-fill').style.width = percent + '%';
        if ($(key + '-bar').getAttribute('aria-valuenow') !== String(percent)) {
            $(key + '-bar').setAttribute('aria-valuenow', String(percent));
            $(key + '-value').textContent = percent + '%';
        }
    }
    $('battery-fill').style.background = readings.battery < 20 ? 'var(--danger)' : '#89d18a';
    $('heat-fill').style.background = state.heat > 80 ? 'var(--danger)' : '#ffc166';
    $('stability-fill').style.background = state.stability < 30 ? 'var(--danger)' : '#8fc8ff';
    // Hysteresis avoids repeatedly announcing borderline heat/stability values.
    const warnings = state.warnings;
    const nextWarnings = {
        battery: readings.battery < (warnings.battery ? 25 : 20),
        heat: state.heat > (warnings.heat ? 75 : 80),
        stability: state.stability < (warnings.stability ? 35 : 30)
    };
    if (Object.keys(warnings).some(key => warnings[key] !== nextWarnings[key])) {
        state.warnings = nextWarnings;
        const messages = [];
        if (nextWarnings.battery) messages.push('Low battery.');
        if (nextWarnings.heat) messages.push('High heat. Release Record to cool down.');
        if (nextWarnings.stability) messages.push('Low stability. Use Stabilize.');
        $('game-alerts').textContent = messages.join(' ') || 'Heat and stability warnings cleared.';
    }
    const milestone = Math.floor(state.progress / 25) * 25;
    if (milestone > state.lastMilestone && milestone < 100) {
        state.lastMilestone = milestone;
        $('game-milestones').textContent = `Progress ${milestone}%. Battery ${Math.round(readings.battery)}%, heat ${Math.round(readings.heat)}%, stability ${Math.round(readings.stability)}%.`;
    }
}
function updateEffects() {
    $('heat-overlay').style.background = `radial-gradient(circle, transparent 40%, rgba(255,0,0,${state.heat / 200}) 100%)`;
    $('viewfinder-container').classList.toggle('glitch-active', state.heat > 85);
}
// --- CANVAS RENDERING WITH PARTICLES ---
const canvas = document.getElementById('game-canvas');
const ctx = canvas.getContext('2d');
let particles = [];

function resizeCanvas() {
    const container = document.getElementById('viewfinder-container');
    canvas.width = container.clientWidth;
    canvas.height = container.clientHeight;
}
window.addEventListener('resize', resizeCanvas);

class Particle {
    constructor(type, w, h) {
        this.type = type;
        this.x = Math.random() * w;
        this.y = Math.random() * h;
        this.size = Math.random() * 3 + 1;
        this.speedY = type === 'snow' || type === 'sand' ? Math.random() * 2 + 1 : Math.random() * 1 - 0.5;
        this.speedX = type === 'wind' ? Math.random() * 5 + 2 : Math.random() * 1 - 0.5;
        this.life = 1;
    }
    update(w, h) {
        this.x += this.speedX;
        this.y += this.speedY;
        if (this.y > h) this.y = 0;
        if (this.x > w) this.x = 0;
    }
    draw(ctx) {
        ctx.fillStyle = this.type === 'snow' ? 'white' : this.type === 'sand' ? '#e9c46a' : this.type === 'neon' ? '#ff006e' : 'rgba(255,255,255,0.5)';
        ctx.beginPath();
        ctx.arc(this.x, this.y, this.size, 0, Math.PI * 2);
        ctx.fill();
    }
}

function renderCanvas() {
    const w = canvas.width, h = canvas.height;

    // Init particles
    if (particles.length === 0 || particles[0].type !== state.dest.particle) {
        particles = [];
        for(let i=0; i<50; i++) particles.push(new Particle(state.dest.particle, w, h));
    }

    if (!ctx) return;
    const shakeIntensity = reducedMotion.matches ? 0 : (100 - state.stability) / 10;
    const shakeX = (Math.random() - 0.5) * shakeIntensity;
    const shakeY = (Math.random() - 0.5) * shakeIntensity;

    ctx.save();
    ctx.translate(shakeX, shakeY);

    // Background Gradient
    const grad = ctx.createLinearGradient(0, 0, 0, h);
    grad.addColorStop(0, state.dest.color);
    grad.addColorStop(1, '#000');
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, w, h);

    // Draw Particles
    particles.forEach(p => { if (!reducedMotion.matches && !state.paused) p.update(w, h); p.draw(ctx); });

    // Simple Scenery
    ctx.fillStyle = 'rgba(0,0,0,0.3)';
    if (state.dest.id.includes('alps') || state.dest.id.includes('patagonia')) {
        ctx.beginPath(); ctx.moveTo(0, h); ctx.lineTo(w*0.3, h*0.4); ctx.lineTo(w*0.6, h); ctx.fill();
        ctx.beginPath(); ctx.moveTo(w*0.4, h); ctx.lineTo(w*0.8, h*0.3); ctx.lineTo(w, h); ctx.fill();
    } else {
        ctx.fillStyle = 'rgba(255,255,200,0.6)';
        ctx.beginPath(); ctx.arc(w*0.7, h*0.3, 40, 0, Math.PI*2); ctx.fill();
    }

    // Viewfinder Overlay
    ctx.strokeStyle = 'rgba(255,255,255,0.4)';
    ctx.lineWidth = 2;
    ctx.strokeRect(w*0.1, h*0.1, w*0.8, h*0.8);
    ctx.beginPath(); ctx.moveTo(w*0.45, h*0.5); ctx.lineTo(w*0.55, h*0.5); ctx.moveTo(w*0.5, h*0.45); ctx.lineTo(w*0.5, h*0.55); ctx.stroke();

    ctx.restore();
}

function endGame() {
    cancelAnimationFrame(frameId);
    releaseAll();
    const title = $('result-title');
    title.textContent = state.won ? '🎬 Perfect Shot Captured!' : 'Shoot failed';
    title.style.color = state.won ? 'var(--gold)' : 'var(--danger)';
    const reason = state.won ? 'Progress reached 100%.' : state.battery <= 0 ? 'Simulated battery depleted.' : 'Simulated camera overheated.';
    $('result-details').innerHTML = `
        <p>${reason}</p>
        <p><strong>Location:</strong> ${state.dest.name}</p>
        <p><strong>Camera:</strong> ${state.cam.name}</p>
        <p><strong>Progress:</strong> ${Math.round(state.progress)}%</p>
        <p><strong>Battery left:</strong> ${Math.round(batteryPercent())}%</p>
        <p><strong>Peak heat:</strong> ${Math.round(state.maxHeat)}%</p>`;
    $('tip-text').textContent = state.cam.tip + ' These are gameplay results, not camera test results.';
    showScreen('result-screen');
}
