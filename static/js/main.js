// API Base URL
const API_URL = '/api';

// ---------- Helpers de país ----------
const ISO3_TO_ISO2 = {
  ARG:'ar', AUS:'au', AUT:'at', AZE:'az', BEL:'be', BHR:'bh', BRA:'br', CAN:'ca',
  CHN:'cn', CZE:'cz', DEN:'dk', ESP:'es', EST:'ee', FIN:'fi', FRA:'fr', DEU:'de', GER:'de',
  GBR:'gb', GRC:'gr', HUN:'hu', IDN:'id', IRL:'ie', ITA:'it', JPN:'jp', KOR:'kr',
  MCO:'mc', MEX:'mx', MYS:'my', NED:'nl', NLD:'nl', NOR:'no', NZL:'nz', PER:'pe',
  POL:'pl', PRT:'pt', QAT:'qa', ROU:'ro', RUS:'ru', SAU:'sa', SGP:'sg', RSA:'za', ZAF:'za',
  SWE:'se', SUI:'ch', CHE:'ch', THA:'th', TUR:'tr', UAE:'ae', USA:'us', UKR:'ua', URY:'uy',
  INT:'un'
};
const GP_HOST_ISO2 = {
  'Australian Grand Prix':'au','Bahrain Grand Prix':'bh','Saudi Arabian Grand Prix':'sa',
  'Japanese Grand Prix':'jp','Chinese Grand Prix':'cn','Miami Grand Prix':'us',
  'Emilia Romagna Grand Prix':'it','Monaco Grand Prix':'mc','Canadian Grand Prix':'ca',
  'Spanish Grand Prix':'es','Austrian Grand Prix':'at','British Grand Prix':'gb',
  'Hungarian Grand Prix':'hu','Belgian Grand Prix':'be','Dutch Grand Prix':'nl',
  'Italian Grand Prix':'it','Azerbaijan Grand Prix':'az','Singapore Grand Prix':'sg',
  'United States Grand Prix':'us','Mexico City Grand Prix':'mx','São Paulo Grand Prix':'br',
  'Las Vegas Grand Prix':'us','Qatar Grand Prix':'qa','Abu Dhabi Grand Prix':'ae'
};
function flagUrl(iso2, size='24x18'){ return `https://flagcdn.com/${size}/${(iso2||'un').toLowerCase()}.png`; }
function pilotIso2(cc){ if(!cc) return 'un'; const up=cc.toUpperCase(); return up.length===2?up.toLowerCase():(ISO3_TO_ISO2[up]||'un'); }
function hostIso2(raceName){ return (GP_HOST_ISO2[raceName] || 'un'); }
function el(id){ return document.getElementById(id); }
function sleep(ms){ return new Promise(r => setTimeout(r, ms)); }
function safeColor(hex){ const h=(hex||'#333333').replace('#',''); return /^[0-9A-Fa-f]{6}$/i.test(h)?h:'333333'; }

// ---------- Normalizador ----------
function canon(s){
  return (s||'').toLowerCase()
    .normalize('NFD').replace(/[\u0300-\u036f]/g,'')
    .replace(/[^a-z0-9]+/g,'')
    .trim();
}

// ---------- Pista local (solo COTA) ----------
const LOCAL_TRACKS = {
  'circuitoftheamericas': '/static/images/tracks/cota.png', // Austin
  'cota': '/static/images/tracks/cota.png'                  // alias
};
function localTrackFor(circuitName){
  return LOCAL_TRACKS[canon(circuitName)] || null;
}

// ---------- (Opcional) Fallbacks remotos que ya tenías ----------
function osmStatic(lat, lng, zoom=14, w=900, h=420){
  return `https://staticmap.openstreetmap.de/staticmap.php?center=${lat},${lng}` +
         `&zoom=${zoom}&size=${w}x${h}&maptype=mapnik&markers=${lat},${lng},red-pushpin`;
}

// ---------- Estado ----------
let currentPredictions = null;

// ---------- UI ----------
function setHostFlag(race){
  const img = el('hostFlag');
  if (!img || !race) return;
  img.src = flagUrl(hostIso2(race.name));
  img.alt = `${race.name} flag`;
}

// Mapa de pista: usa local para COTA, si no, llama a tu backend /track-map
function setTrackMap(race){
  const img = el('trackMapImg');
  const sub = el('trackSub');
  if (!img || !race) return;

  // 1) COTA desde archivo local
  const local = localTrackFor(race.circuit);
  if (local) {
    img.src = `${local}?v=2`; // bust caché
    img.onerror = () => { img.src = `${local}?v=${Date.now()}`; };
    if (sub) sub.textContent = `${race.circuit} • ${race.location}`;
    return;
  }

  // 2) Resto de circuitos: backend /track-map
  const params = new URLSearchParams({
    c: race.circuit || '',
    name: race.name || '',
    lat: race.lat || '',
    lng: race.lng || '',
    w: 1400,
    t: Date.now() // bust caché
  });
  img.src = `/track-map?${params.toString()}`;
  img.onerror = () => {
    // último recurso: placeholder
    img.src = 'https://via.placeholder.com/900x420/1d1d26/ffffff?text=Track+map+unavailable';
  };
  if (sub) sub.textContent = `${race.circuit} • ${race.location}`;
}

// ---------- Principal ----------
async function runPrediction() {
  const btn = el('predictBtn');
  const loading = el('loadingOverlay');
  const resultsSection = el('resultsSection');
  const rankingGrid = el('rankingGrid');

  btn.disabled = true; btn.style.opacity = '0.5';
  loading.classList.add('active');
  rankingGrid.innerHTML = '';
  resultsSection.classList.remove('active');

  try {
    const response = await fetch(`${API_URL}/predict`);
    const data = await response.json();
    if (!data.success) throw new Error(data.error || 'Error en la predicción');

    setHostFlag(data.race);
    setTrackMap(data.race); // no hace falta await

    currentPredictions = data.predictions;
    await sleep(600);
    displayResults(currentPredictions);

  } catch (error) {
    console.error('Error:', error);
    alert('Error al obtener predicción: ' + error.message);
  } finally {
    loading.classList.remove('active');
    btn.disabled = false; btn.style.opacity = '1';
  }
}

// ---------- Render ----------
function displayResults(predictions) {
  const rankingGrid = el('rankingGrid');
  const resultsSection = el('resultsSection');

  rankingGrid.innerHTML = '';
  predictions.forEach((driver) => rankingGrid.appendChild(createDriverCard(driver)));
  resultsSection.classList.add('active');
  setTimeout(() => resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' }), 300);
}

function createDriverCard(driver) {
  const card = document.createElement('div');
  card.className = 'driver-card';
  card.style.borderLeftColor = driver.color || '#FFFFFF';

  const positionBadge = document.createElement('div');
  positionBadge.className = 'position-badge';
  positionBadge.innerHTML = `<div class="position-number">${driver.position}</div>`;

  const imageContainer = document.createElement('div');
  imageContainer.className = 'driver-image-container';
  const col = safeColor(driver.color);
  imageContainer.innerHTML = `
    <img src="${driver.image}"
         alt="${driver.name}"
         class="driver-image"
         onerror="this.src='https://via.placeholder.com/200x200/${col}/FFFFFF?text=${driver.code}'">
    <div class="driver-number-bg">${driver.number}</div>
  `;

  const info = document.createElement('div');
  info.className = 'driver-info';
  const iso2 = pilotIso2(driver.country);
  info.innerHTML = `
    <div class="driver-name">
      <img class="driver-flag" src="${flagUrl(iso2)}" alt="${iso2.toUpperCase()}">
      <span>${driver.name}</span>
    </div>
    <div class="driver-team">${driver.team}</div>
  `;

  const probability = document.createElement('div');
  probability.className = 'probability-badge';
  const p = Number(driver.probability || 0);
  probability.innerHTML = `
    <div class="probability-value">${p.toFixed(1)}%</div>
    <div class="probability-label">WIN PROB</div>
  `;

  card.appendChild(positionBadge);
  card.appendChild(imageContainer);
  card.appendChild(info);
  card.appendChild(probability);
  return card;
}
// window.addEventListener('load', () => setTimeout(runPrediction, 1000)); // opcional
