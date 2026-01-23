
// API Base URL (relative as we serve from the same origin)
const API_URL = '/api';

let allStops = [];

// Load stops on startup
document.addEventListener('DOMContentLoaded', async () => {
    try {
        const res = await fetch(`${API_URL}/stops`);
        if (res.ok) {
            allStops = await res.json();
        }
    } catch (e) {
        console.error("Failed to load stops", e);
    }

    setupAutocomplete('start-point', 'start-suggestions');
    setupAutocomplete('end-point', 'end-suggestions');
});

function setupAutocomplete(inputId, listId) {
    const input = document.getElementById(inputId);
    const list = document.getElementById(listId);

    input.addEventListener('input', function () {
        const val = this.value;
        list.innerHTML = '';

        if (!val) {
            list.style.display = 'none';
            return;
        }

        // Filter matches
        const matches = allStops.filter(s => s.toLowerCase().startsWith(val.toLowerCase()));

        if (matches.length > 0) {
            matches.slice(0, 5).forEach(m => { // Limit to 5 suggestions
                const div = document.createElement('div');
                div.className = 'autocomplete-item';
                // Highlight match
                const regex = new RegExp(`^(${val})`, 'i');
                div.innerHTML = m.replace(regex, "<strong>$1</strong>");

                div.addEventListener('click', function () {
                    input.value = m;
                    list.style.display = 'none';
                });
                list.appendChild(div);
            });
            list.style.display = 'block';
        } else {
            list.style.display = 'none';
        }
    });

    // Close when clicking outside
    document.addEventListener('click', function (e) {
        if (e.target !== input) {
            list.style.display = 'none';
        }
    });
}

function switchTab(tabName) {
    ['search', 'lines', 'admin'].forEach(t => {
        document.getElementById(`tab-${t}`).classList.add('hidden');

        const navBtn = document.getElementById(`nav-${t}`);
        const ind = document.getElementById(`ind-${t}`);

        if (navBtn) {
            navBtn.classList.remove('text-red-500', 'active-nav-item');
            navBtn.classList.add('text-slate-300');
        }
        if (ind) {
            ind.classList.add('hidden');
        }
    });

    document.getElementById(`tab-${tabName}`).classList.remove('hidden');

    const activeBtn = document.getElementById(`nav-${tabName}`);
    const activeInd = document.getElementById(`ind-${tabName}`);

    if (activeBtn) {
        activeBtn.classList.remove('text-slate-300');
        activeBtn.classList.add('text-red-500', 'active-nav-item');
    }
    if (activeInd) {
        activeInd.classList.remove('hidden');
    }

    if (tabName === 'lines') renderLines();
}

async function renderLines() {
    const container = document.getElementById('lines-container');
    container.innerHTML = '<div class="col-span-3 text-center text-slate-400 flex items-center justify-center gap-2"><i class="fas fa-circle-notch fa-spin"></i> Chargement...</div>';

    try {
        const response = await fetch(`${API_URL}/buses`);
        const busData = await response.json();

        document.getElementById('bus-count-val').innerText = busData.length;

        if (busData.length === 0) {
            container.innerHTML = '<div class="col-span-3 text-center text-slate-400">Aucun bus trouvé.</div>';
            return;
        }

        container.innerHTML = busData.map((bus, index) => {
            // Default colors if not defined
            const colorTop = bus.color_top || '#94a3b8';
            const colorBottom = bus.color_bottom || '#64748b';
            const colorMiddle = bus.color_middle;

            let gradient;
            if (colorMiddle) {
                gradient = `linear-gradient(to bottom, 
                            ${colorTop} 0%, ${colorTop} 40%, 
                            ${colorMiddle} 40%, ${colorMiddle} 60%, 
                            ${colorBottom} 60%, ${colorBottom} 100%)`;
            } else {
                gradient = `linear-gradient(to bottom, 
                            ${colorTop} 0%, ${colorTop} 50%, 
                            ${colorBottom} 50%, ${colorBottom} 100%)`;
            }

            // Stocker les données du bus dans une variable globale
            if (!window.busData) window.busData = {};
            window.busData[`bus_${index}`] = bus;

            return `
                    <div class="bus-card bg-white/80 p-5 rounded-3xl border border-white hover:shadow-xl transition-all group cursor-pointer active:scale-95 duration-200" 
                         data-bus-index="${index}"
                         style="border-color: ${colorTop}20;">
                        <div class="flex items-center gap-4 mb-4">
                            <div class="w-16 h-16 rounded-2xl flex items-center justify-center shadow-lg transition-all group-hover:scale-105"
                                 style="background: ${gradient};">
                                <i class="fas fa-bus text-white text-2xl drop-shadow-lg"></i>
                            </div>
                            <div class="flex-1">
                                <div class="inline-block px-3 py-1 rounded-xl font-black text-sm mb-2 shadow-sm bg-slate-100 text-slate-600 border border-slate-200">
                                    ${bus.number}
                                </div>
                                <h4 class="font-bold text-slate-800 leading-tight text-sm">${bus.route}</h4>
                            </div>
                        </div>
                        <div class="flex flex-wrap gap-1">
                            ${bus.stops.slice(0, 3).map(s => `<span class="text-[9px] font-bold bg-slate-50 px-2 py-1 rounded-lg text-slate-400 border border-slate-100">${s}</span>`).join('')}
                            ${bus.stops.length > 3 ? `<span class="text-[9px] font-bold bg-slate-100 px-2 py-1 rounded-lg text-slate-500 border border-slate-200">+${bus.stops.length - 3}</span>` : ''}
                        </div>
                    </div>
                `}).join('');

        // Ajouter les écouteurs d'événements après la génération HTML
        container.querySelectorAll('.bus-card').forEach(card => {
            card.addEventListener('click', function () {
                const busIndex = this.getAttribute('data-bus-index');
                const bus = window.busData[`bus_${busIndex}`];
                console.log('Bus cliqué:', bus); // Debug
                openDetailsSafe(bus);
            });
        });
    } catch (error) {
        console.error("Erreur de chargement:", error);
        container.innerHTML = '<div class="col-span-3 text-center text-red-400">Erreur lors du chargement des données.</div>';
    }
}

async function findTrip() {
    const start = document.getElementById('start-point').value.trim();
    const end = document.getElementById('end-point').value.trim();

    if (!start || !end) {
        showToast("Veuillez remplir le départ et la destination");
        return;
    }

    const wrapper = document.getElementById('layout-wrapper');
    const resultsSide = document.getElementById('results-side');

    // Effet Split
    wrapper.classList.add('layout-split');
    resultsSide.classList.remove('hidden');

    const container = document.getElementById('results-container');
    container.innerHTML = `<div class="p-10 text-center"><i class="fas fa-circle-notch fa-spin text-mada-red text-3xl"></i></div>`;

    try {
        const response = await fetch(`${API_URL}/search`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ start, end })
        });

        if (response.status === 404) {
            container.innerHTML = `
                         <div class="bg-white border border-slate-100 p-8 rounded-[2.5rem] shadow-xl shadow-slate-100/50 animate-up text-center">
                            <i class="fas fa-search-minus text-4xl text-slate-300 mb-4"></i>
                            <h4 class="font-bold text-slate-700">Aucun itinéraire trouvé</h4>
                            <p class="text-xs text-slate-400 mt-2">Essayez d'autres arrêts ou noms de lieu.</p>
                         </div>
                    `;
            return;
        }

        const result = await response.json();

        // Unified handling for complex routes (Graph output)
        if (result.type === 'complex_route' || result.type === 'direct_list' || result.type === 'transfer_list') {
            // Note: direct_list and transfer_list are legacy types from previous steps, 
            // but the backend now returns 'complex_route'. Kept for safety/fallback if partial deploy.

            const routes = result.routes || [];

            container.innerHTML = routes.map((option, idx) => {
                const legs = option.legs || []; // Array of bus segments
                const totalStops = option.total_stops;
                const score = option.score;

                // Helper to render bus icon gradient
                const renderBusAttributes = (bus) => {
                    const colorTop = bus.color_top || '#94a3b8';
                    const colorBottom = bus.color_bottom || '#64748b';
                    const colorMiddle = bus.color_middle;

                    let gradient;
                    if (colorMiddle) {
                        gradient = `linear-gradient(to bottom, 
                                     ${colorTop} 0%, ${colorTop} 40%, 
                                     ${colorMiddle} 40%, ${colorMiddle} 60%, 
                                     ${colorBottom} 60%, ${colorBottom} 100%)`;
                    } else {
                        gradient = `linear-gradient(to bottom, 
                                     ${colorTop} 0%, ${colorTop} 50%, 
                                     ${colorBottom} 50%, ${colorBottom} 100%)`;
                    }
                    return gradient;
                };

                // Generate HTML for each leg
                const legsHtml = legs.map((leg, legIdx) => {
                    const busGradient = renderBusAttributes(leg);
                    const isLast = legIdx === legs.length - 1;

                    return `
                                <div class="flex gap-4 relative ${!isLast ? 'mb-6' : ''}">
                                    <div class="w-4 h-4 rounded-full ${legIdx === 0 ? 'bg-blue-500' : 'bg-mada-red'} border-2 border-white shadow-md absolute -left-[7px] top-4 z-10"></div>
                                    
                                    <div class="w-12 h-12 rounded-2xl text-white flex items-center justify-center text-xl shadow-lg flex-shrink-0 mt-0"
                                         style="background: ${busGradient};">
                                        <i class="fas fa-bus drop-shadow-md"></i>
                                    </div>

                                    <div class="bg-slate-50/50 border border-slate-100 p-4 rounded-2xl flex-1 flex flex-col justify-center relative hover:bg-white transition-colors">
                                        <div class="flex items-center justify-between mb-1">
                                            <div class="flex items-center gap-2">
                                                <span class="text-sm font-black text-slate-800">Bus ${leg.busNumber}</span>
                                            </div>
                                            <span class="text-[9px] font-bold text-slate-400 bg-white px-2 py-0.5 rounded border border-slate-200">${leg.stops_count} arrêts</span>
                                        </div>
                                        
                                        <div class="flex flex-col gap-0.5">
                                            <div class="flex items-center gap-1">
                                                <i class="fas fa-play text-[8px] text-slate-300"></i>
                                                <p class="text-[10px] font-bold text-slate-600 truncate w-40">De : ${leg.from}</p>
                                            </div>
                                            <div class="flex items-center gap-1">
                                                <i class="fas fa-stop text-[8px] text-slate-300"></i>
                                                <p class="text-[10px] font-bold text-slate-600 truncate w-40">Vers : ${leg.to}</p>
                                            </div>
                                        </div>
                                    </div>
                                </div>
                    `;
                }).join('');

                return `
                        <div class="bg-white border border-slate-100 p-6 rounded-[2.5rem] shadow-xl shadow-slate-100/50 animate-up mb-6">
                            <div class="flex items-center justify-between mb-4">
                                <div class="flex items-center gap-3">
                                    <span class="w-8 h-8 rounded-full ${legs.length > 1 ? 'bg-purple-500' : 'bg-green-500'} text-white flex items-center justify-center text-[10px] shadow-lg ${legs.length > 1 ? 'shadow-purple-200' : 'shadow-green-200'}">
                                        <i class="fas ${legs.length > 1 ? 'fa-shuffle' : 'fa-check'}"></i>
                                    </span>
                                    <span class="text-xs font-black ${legs.length > 1 ? 'text-purple-600' : 'text-green-600'} uppercase tracking-widest">
                                        Option ${idx + 1}
                                    </span>
                                </div>
                                <span class="text-[10px] font-bold bg-slate-100 text-slate-500 px-2 py-1 rounded-lg">~ ${totalStops} arrêts total</span>
                            </div>
                            
                            <div class="space-y-8 relative ml-2">
                                <div class="absolute left-[11px] top-2 bottom-2 w-0.5 border-l-2 border-dashed border-slate-200"></div>
                                ${legsHtml}
                            </div>
                        </div>
                    `;
            }).join('');
        }

    } catch (error) {
        console.error("Erreur recherche:", error);
        container.innerHTML = `
                         <div class="bg-white border border-red-100 p-8 rounded-[2.5rem] shadow-xl shadow-red-100/50 animate-up text-center">
                            <i class="fas fa-exclamation-triangle text-4xl text-red-300 mb-4"></i>
                            <h4 class="font-bold text-red-700">Erreur technique</h4>
                            <p class="text-xs text-red-400 mt-2">Impossible de contacter le serveur.</p>
                         </div>
                    `;
    }
}

function resetSearch() {
    const wrapper = document.getElementById('layout-wrapper');
    const resultsSide = document.getElementById('results-side');

    wrapper.classList.remove('layout-split');
    resultsSide.classList.add('hidden');
    document.getElementById('start-point').value = "";
    document.getElementById('end-point').value = "";
}

function swapLocations() {
    const s = document.getElementById('start-point');
    const e = document.getElementById('end-point');
    [s.value, e.value] = [e.value, s.value];
}

function showToast(msg) {
    const t = document.getElementById('toast');
    document.getElementById('toast-text').innerText = msg;
    t.classList.remove('opacity-0', 'translate-y-[-20px]');
    setTimeout(() => {
        t.classList.add('opacity-0', 'translate-y-[-20px]');
    }, 3000);
}

function openDetails(num, route, stopsString, c1, c2, c3) {
    document.getElementById('detail-num').innerText = num;
    document.getElementById('detail-route').innerText = route;

    // Build Itinerary Timeline
    const container = document.getElementById('itinerary-timeline');
    container.innerHTML = ''; // Clear previous

    const stops = stopsString.split(';;;');

    if (stops.length > 0) {
        // Line
        container.innerHTML += `<div class="absolute left-[7px] top-2 bottom-2 w-0.5 bg-slate-100"></div>`;

        // First Stop
        const start = stops[0];
        container.innerHTML += `
                    <div class="relative flex items-center gap-4">
                        <div class="absolute -left-[24px] w-4 h-4 rounded-full bg-white border-4 border-red-500 z-10"></div>
                        <div>
                            <span class="text-[10px] font-black text-red-500 uppercase block leading-none">Départ</span>
                            <span class="text-sm font-bold text-slate-800">${start}</span>
                        </div>
                    </div>
                 `;

        // Middle Stops
        if (stops.length > 2) {
            const middle = stops.slice(1, stops.length - 1);
            // Show all middle stops
            middle.forEach(s => {
                container.innerHTML += `
                            <div class="relative flex items-center gap-4 py-1">
                                <div class="absolute -left-[20px] w-2 h-2 rounded-full bg-slate-300 z-10"></div>
                                <span class="text-xs text-slate-500 font-medium">${s}</span>
                            </div>
                         `;
            });
        } else if (stops.length === 2) {
            // Only start and end, no middle
        }

        // Last Stop
        const end = stops[stops.length - 1];
        if (stops.length > 1) { // Only show end if different from start (valid route)
            container.innerHTML += `
                        <div class="relative flex items-center gap-4 pt-2">
                            <div class="absolute -left-[24px] w-4 h-4 rounded-full bg-white border-4 border-slate-900 z-10"></div>
                            <div>
                                <span class="text-[10px] font-black text-slate-900 uppercase block leading-none">Terminus</span>
                                <span class="text-sm font-bold text-slate-800">${end}</span>
                            </div>
                        </div>
                     `;
        }
    }

    document.getElementById('svg-top').setAttribute('fill', c1);

    // Handle middle color
    const midRect = document.getElementById('svg-mid');
    if (c2 === 'none' || c2 === 'undefined' || !c2) {
        midRect.setAttribute('fill', c1); // or merge with top/bottom
        midRect.setAttribute('height', '0'); // Hide middle strip essentially
    } else {
        midRect.setAttribute('fill', c2);
        midRect.setAttribute('height', '10');
    }

    document.getElementById('svg-bot').setAttribute('fill', c3);

    document.getElementById('busDrawer').classList.add('active');
    document.getElementById('overlay').classList.add('active');
    document.body.style.overflow = 'hidden';
}

// Nouvelle fonction sécurisée qui utilise l'objet bus directement
function openDetailsSafe(bus) {
    console.log('openDetailsSafe appelé avec:', bus); // Debug

    if (!bus) {
        console.error('Aucune donnée de bus fournie');
        return;
    }

    document.getElementById('detail-num').innerText = bus.number || 'N/A';
    document.getElementById('detail-route').innerText = bus.route || 'Route inconnue';

    // Build Itinerary Timeline
    const container = document.getElementById('itinerary-timeline');
    container.innerHTML = ''; // Clear previous

    const stops = bus.stops || [];
    console.log('Arrêts du bus:', stops); // Debug

    if (stops.length > 0) {
        // Line
        container.innerHTML += `<div class="absolute left-[7px] top-2 bottom-2 w-0.5 bg-slate-100"></div>`;

        // First Stop
        const start = stops[0];
        container.innerHTML += `
                    <div class="relative flex items-center gap-4">
                        <div class="absolute -left-[24px] w-4 h-4 rounded-full bg-white border-4 border-red-500 z-10"></div>
                        <div>
                            <span class="text-[10px] font-black text-red-500 uppercase block leading-none">Départ</span>
                            <span class="text-sm font-bold text-slate-800">${start}</span>
                        </div>
                    </div>
                 `;

        // Middle Stops
        if (stops.length > 2) {
            const middle = stops.slice(1, stops.length - 1);
            // Show all middle stops
            middle.forEach(s => {
                container.innerHTML += `
                            <div class="relative flex items-center gap-4 py-1">
                                <div class="absolute -left-[20px] w-2 h-2 rounded-full bg-slate-300 z-10"></div>
                                <span class="text-xs text-slate-500 font-medium">${s}</span>
                            </div>
                         `;
            });
        } else if (stops.length === 2) {
            // Only start and end, no middle
        }

        // Last Stop
        const end = stops[stops.length - 1];
        if (stops.length > 1) { // Only show end if different from start (valid route)
            container.innerHTML += `
                        <div class="relative flex items-center gap-4 pt-2">
                            <div class="absolute -left-[24px] w-4 h-4 rounded-full bg-white border-4 border-slate-900 z-10"></div>
                            <div>
                                <span class="text-[10px] font-black text-slate-900 uppercase block leading-none">Terminus</span>
                                <span class="text-sm font-bold text-slate-800">${end}</span>
                            </div>
                        </div>
                     `;
        }
    }

    // Couleurs du bus
    const colorTop = bus.color_top || '#94a3b8';
    const colorBottom = bus.color_bottom || '#64748b';
    const colorMiddle = bus.color_middle;

    document.getElementById('svg-top').setAttribute('fill', colorTop);

    // Handle middle color
    const midRect = document.getElementById('svg-mid');
    if (colorMiddle === 'none' || colorMiddle === 'undefined' || !colorMiddle) {
        midRect.setAttribute('fill', colorTop); // or merge with top/bottom
        midRect.setAttribute('height', '0'); // Hide middle strip essentially
    } else {
        midRect.setAttribute('fill', colorMiddle);
        midRect.setAttribute('height', '10');
    }

    document.getElementById('svg-bot').setAttribute('fill', colorBottom);

    document.getElementById('busDrawer').classList.add('active');
    document.getElementById('overlay').classList.add('active');
    document.body.style.overflow = 'hidden';
}

function closeDetails() {
    document.getElementById('busDrawer').classList.remove('active');
    document.getElementById('overlay').classList.remove('active');
    document.body.style.overflow = 'auto';
}


function updateBusPreview() {
    const colorTop = document.getElementById('bus-color-top').value;
    const colorBottom = document.getElementById('bus-color-bottom').value;
    const hasMiddle = document.getElementById('has-middle-color').checked;
    const colorMiddle = document.getElementById('bus-color-middle').value;
    const preview = document.getElementById('bus-preview');
    const middleInput = document.getElementById('bus-color-middle');

    if (hasMiddle) {
        middleInput.disabled = false;
        middleInput.classList.remove('opacity-30', 'cursor-not-allowed');
        middleInput.classList.add('cursor-pointer');
        preview.style.background = `linear-gradient(to bottom, 
                    ${colorTop} 0%, ${colorTop} 40%, 
                    ${colorMiddle} 40%, ${colorMiddle} 60%, 
                    ${colorBottom} 60%, ${colorBottom} 100%)`;
    } else {
        middleInput.disabled = true;
        middleInput.classList.add('opacity-30', 'cursor-not-allowed');
        middleInput.classList.remove('cursor-pointer');
        preview.style.background = `linear-gradient(to bottom, 
                    ${colorTop} 0%, ${colorTop} 50%, 
                    ${colorBottom} 50%, ${colorBottom} 100%)`;
    }
}

async function addNewBus() {
    const num = document.getElementById('bus-num').value.trim();
    const coop = document.getElementById('bus-coop').value.trim();
    const routeForth = document.getElementById('bus-route-forth').value.trim();
    const routeBack = document.getElementById('bus-route-back').value.trim();
    const colorTop = document.getElementById('bus-color-top').value;
    const colorBottom = document.getElementById('bus-color-bottom').value;
    const colorMiddle = document.getElementById('has-middle-color').checked ?
        document.getElementById('bus-color-middle').value : null;

    if (!num) {
        showToast("Veuillez entrer le numéro de ligne.");
        return;
    }

    if (!routeForth) {
        showToast("Veuillez entrer au moins l'itinéraire aller.");
        return;
    }

    try {
        const response = await fetch(`${API_URL}/bus`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                number: num,
                cooperative: coop,
                route_forth: routeForth,
                route_back: routeBack,
                color_top: colorTop,
                color_middle: colorMiddle,
                color_bottom: colorBottom
            })
        });

        if (response.ok) {
            const data = await response.json();
            let message = data.message || "Ligne enregistrée avec succès !";
            if (data.auto_reverse) {
                message += " (Retour auto-généré)";
            }
            showToast(message);

            document.getElementById('bus-num').value = '';
            document.getElementById('bus-coop').value = '';
            document.getElementById('bus-route-forth').value = '';
            document.getElementById('bus-route-back').value = '';
            document.getElementById('bus-color-top').value = '#FFFFFF';
            document.getElementById('bus-color-bottom').value = '#0000FF';
            document.getElementById('bus-color-middle').value = '#FF0000';
            document.getElementById('has-middle-color').checked = false;
            updateBusPreview();

            // Refresh stops as well if new ones were added
            fetch(`${API_URL}/stops`).then(r => r.json()).then(d => allStops = d);
            setTimeout(() => switchTab('lines'), 800);
        } else {
            const errorText = await response.text();
            let errMsg = "Erreur lors de l'enregistrement.";
            try {
                const errJson = JSON.parse(errorText);
                errMsg = errJson.error || errMsg;
            } catch (parseErr) {
                console.error("Non-JSON error response:", errorText);
            }
            showToast(errMsg);
        }
    } catch (e) {
        console.error("Fetch error:", e);
        showToast("Erreur de connexion serveur. Vérifiez que le serveur Flask tourne sur http://localhost:5000");
    }
}

// Fonctions pour le modal Info
function openInfoModal() {
    document.getElementById('infoModal').style.display = 'flex';
    document.body.style.overflow = 'hidden';
}

function closeInfoModal() {
    document.getElementById('infoModal').style.display = 'none';
    document.body.style.overflow = 'auto';
}

// Quintuple clic secret pour accéder à l'admin
let clickCount = 0;
let clickTimer = null;

document.addEventListener('DOMContentLoaded', function () {
    const busCountElement = document.getElementById('bus-count-val');

    if (busCountElement) {
        busCountElement.addEventListener('click', function () {
            clickCount++;

            // Réinitialiser après 1 seconde sans clic
            clearTimeout(clickTimer);
            clickTimer = setTimeout(function () {
                clickCount = 0;
            }, 1000);

            // Vérifier si on a 5 clics
            if (clickCount === 5) {
                clickCount = 0;
                clearTimeout(clickTimer);
                switchTab('admin');
                showToast("Accès admin activé !");
            }
        });
    }
});
// Easter Egg Logic
let mapClickCount = 0;
let mapClickTimeout;

function handleMapClick() {
    mapClickCount++;
    clearTimeout(mapClickTimeout);

    // Reset after 1 second if sequence not completed
    mapClickTimeout = setTimeout(() => {
        mapClickCount = 0;
    }, 1000);

    if (mapClickCount === 3) {
        mapClickCount = 0;
        clearTimeout(mapClickTimeout);
        triggerEasterEgg();
    }
}

function triggerEasterEgg() {
    const modal = document.getElementById('easter-egg-modal');
    const bgData = document.getElementById('bg-data');

    // Génération de fausses données de logs en arrière-plan
    let fakeCode = "";
    for (let i = 0; i < 60; i++) {
        fakeCode += `NODE_AUTH: OK | LAT: -18.${Math.floor(Math.random() * 9999)} | STREAM: ${Math.random().toString(36).substring(7)}\n`;
    }
    bgData.innerText = fakeCode.repeat(5);

    modal.style.display = 'flex';
    document.body.style.overflow = 'hidden'; // Bloque le défilement
}

function closeEasterEgg() {
    document.getElementById('easter-egg-modal').style.display = 'none';
    document.body.style.overflow = 'auto'; // Réactive le défilement
}
