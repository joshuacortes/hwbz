// HWBZ Staffing — Jobs search, filter & pagination
// Filters apply to the FULL dataset first, then results are paginated,
// so a search/filter always covers every job, not just the current page.
// State is kept in the URL (?q=&role=&county=&type=&days=&sort=&page=)
// so filtered views are shareable and footer/career pages can deep-link in.

const JOBS_JSON = 'data/jobs.json';
const PER_PAGE = 20;

const ROLES = [
  { value: 'caregiver', label: 'Caregiver', keys: ['caregiver', 'care giver', 'home health aide', 'hha', 'home care aide', 'care professional', 'in-home caregiver'] },
  { value: 'cna', label: 'CNA', keys: ['cna', 'certified nursing assistant', 'certified nurse aide', 'nursing assistant', 'nursing attendant', 'nurse tech', 'nursing aide'] },
  { value: 'lvn', label: 'LVN', keys: ['lvn', 'licensed vocational nurse', 'licensed practical nurse', 'lpn', 'vocational nurse'] },
  { value: 'resident-assistant', label: 'Resident Assistant', keys: ['resident assistant', 'resident care assistant'] },
  { value: 'patient-transporter', label: 'Patient Transporter', keys: ['patient transporter', 'patient transport tech', 'transporter'] },
  { value: 'medical-receptionist', label: 'Medical Receptionist', keys: ['medical receptionist', 'receptionist', 'patient access', 'admitting', 'unit secretary', 'medical unit clerk', 'medical support assistant', 'medical assistant'] },
  { value: 'healthcare-support', label: 'Healthcare Support (Entry Level)', keys: ['healthcare support', 'health care support', 'healthcare support entry', 'care assistant', 'health aide', 'patient care assistant', 'med tech', 'care tech', 'attendant', 'neurodiagnostic assistant'] },
];

const COUNTIES = ['Kern', 'San Bernardino', 'Orange', 'Ventura', 'Riverside', 'Los Angeles', 'Other'];

// City -> county fallback for listings that only name a city
const CITY_COUNTY = {
  'bakersfield': 'Kern', 'delano': 'Kern', 'tehachapi': 'Kern', 'wasco': 'Kern', 'shafter': 'Kern',
  'san bernardino': 'San Bernardino', 'fontana': 'San Bernardino', 'ontario': 'San Bernardino',
  'rancho cucamonga': 'San Bernardino', 'victorville': 'San Bernardino', 'redlands': 'San Bernardino',
  'upland': 'San Bernardino', 'chino': 'San Bernardino', 'hesperia': 'San Bernardino',
  'irvine': 'Orange', 'santa ana': 'Orange', 'anaheim': 'Orange', 'huntington beach': 'Orange',
  'costa mesa': 'Orange', 'orange': 'Orange', 'fullerton': 'Orange', 'garden grove': 'Orange',
  'ventura': 'Ventura', 'oxnard': 'Ventura', 'thousand oaks': 'Ventura', 'simi valley': 'Ventura',
  'camarillo': 'Ventura', 'moorpark': 'Ventura',
  'riverside': 'Riverside', 'moreno valley': 'Riverside', 'temecula': 'Riverside',
  'corona': 'Riverside', 'palm springs': 'Riverside', 'murrieta': 'Riverside', 'hemet': 'Riverside',
  'los angeles': 'Los Angeles',
};

function escapeHtml(text) {
  if (!text) return "";
  return String(text)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function isWithinDays(postedDate, days) {
  const posted = new Date(postedDate);
  if (isNaN(posted)) return true; // undated listings stay visible
  return (Date.now() - posted.getTime()) / (1000 * 60 * 60 * 24) <= days;
}

function formatDate(dateStr) {
  const d = new Date(dateStr);
  if (isNaN(d)) return dateStr || '';
  return `${d.getMonth() + 1}/${d.getDate()}/${d.getFullYear()}`;
}

// Role is derived from the job text so hand-posted and imported jobs
// all filter the same way, even when no role field exists in the data.
function deriveRole(job) {
  const hay = `${job.title || ''} ${job.description || ''}`.toLowerCase();
  for (const role of ROLES) {
    if (role.keys.some(k => hay.includes(k))) return role.value;
  }
  return 'other';
}

function deriveCounty(job) {
  const loc = (job.location || '').toLowerCase();
  for (const county of COUNTIES) {
    if (county !== 'Other' && loc.includes(county.toLowerCase())) return county;
  }
  for (const [city, county] of Object.entries(CITY_COUNTY)) {
    if (loc.includes(city)) return county;
  }
  return 'Other';
}

// Job-type options are built from the data itself (Full-time, Part-time,
// Per Diem, Contract, …) so new types show up automatically.
function deriveTypeOptions(jobs) {
  const seen = new Map();
  jobs.forEach(j => {
    const raw = (j.type || '').trim();
    if (!raw) return;
    const key = raw.toLowerCase();
    if (!seen.has(key)) seen.set(key, raw);
  });
  return [...seen.values()].sort();
}

async function loadJobs() {
  try {
    const res = await fetch(JOBS_JSON);
    if (!res.ok) throw new Error("Failed to load jobs.json");
    const data = await res.json();
    return Array.isArray(data) ? data : [];
  } catch (err) {
    console.error(err);
    return [];
  }
}

function readStateFromUrl() {
  const p = new URLSearchParams(window.location.search);
  return {
    q: p.get('q') || '',
    role: p.get('role') || '',
    county: p.get('county') || '',
    type: p.get('type') || '',
    days: p.get('days') || '',
    sort: p.get('sort') || 'newest',
    page: Math.max(1, parseInt(p.get('page') || '1', 10) || 1),
  };
}

function writeStateToUrl(state) {
  const p = new URLSearchParams();
  if (state.q) p.set('q', state.q);
  if (state.role) p.set('role', state.role);
  if (state.county) p.set('county', state.county);
  if (state.type) p.set('type', state.type);
  if (state.days) p.set('days', state.days);
  if (state.sort && state.sort !== 'newest') p.set('sort', state.sort);
  if (state.page > 1) p.set('page', String(state.page));
  const qs = p.toString();
  history.replaceState(null, '', qs ? `${location.pathname}?${qs}` : location.pathname);
}

function applyFilters(jobs, state) {
  const words = state.q.toLowerCase().split(/\s+/).filter(Boolean);
  const days = state.days ? parseInt(state.days, 10) : null;

  const filtered = jobs.filter(job => {
    if (state.role && deriveRole(job) !== state.role) return false;
    if (state.county && deriveCounty(job) !== state.county) return false;
    if (state.type && (job.type || '').toLowerCase() !== state.type.toLowerCase()) return false;
    if (days && !isWithinDays(job.posted, days)) return false;
    if (words.length) {
      const hay = `${job.title || ''} ${job.company || ''} ${job.location || ''} ${job.type || ''} ${job.description || ''}`.toLowerCase();
      if (!words.every(w => hay.includes(w))) return false;
    }
    return true;
  });

  if (state.sort === 'oldest') {
    filtered.sort((a, b) => new Date(a.posted || 0) - new Date(b.posted || 0));
  } else if (state.sort === 'title') {
    filtered.sort((a, b) => (a.title || '').localeCompare(b.title || ''));
  } else {
    filtered.sort((a, b) => new Date(b.posted || 0) - new Date(a.posted || 0));
  }
  return filtered;
}

const DESKTOP_SPLIT = window.matchMedia("(min-width: 1024px)");
let currentPageJobs = [];
let selectedIndex = 0;

function jobCardHtml(job, index) {
  const descriptionHtml = (job.description || "")
    .replace(/\\n/g, "<br>")
    .replace(/\n/g, "<br>");
  const isExternal = (job.apply_url || "").startsWith("http");
  const applyTarget = isExternal ? ' target="_blank" rel="noopener"' : "";
  const sourceHtml = job.source === "Adzuna"
    ? `<p><small>Listing via <a href="https://www.adzuna.com" target="_blank" rel="noopener">Adzuna</a></small></p>`
    : (job.source ? `<p><small>Listing via ${escapeHtml(job.source)}</small></p>` : "");

  return `
    <div class="accordion" data-index="${index}">
      <button class="accordion-header" type="button" data-index="${index}">
        <div><strong>${escapeHtml(job.title)}</strong> — ${escapeHtml(job.company)}</div>
        <div style="font-size:14px; color:#555;">${escapeHtml(job.location)}${job.type ? ` · ${escapeHtml(job.type)}` : ''}</div>
      </button>
      <div class="accordion-body">
        <p>${descriptionHtml}</p>
        <div class="job-actions">
          <a href="${escapeHtml(job.apply_url)}" class="apply-button"${applyTarget}>Apply Now</a>
          ${job.view_all_url ? `<a href="${escapeHtml(job.view_all_url)}" class="view-all-button">View All Jobs</a>` : ""}
        </div>
        <p><em>Posted: ${formatDate(job.posted)}</em></p>
        ${sourceHtml}
      </div>
    </div>`;
}

// Right-hand detail pane (desktop split view)
function jobDetailHtml(job) {
  const descriptionHtml = (job.description || "")
    .replace(/\\n/g, "<br>")
    .replace(/\n/g, "<br>");
  const isExternal = (job.apply_url || "").startsWith("http");
  const applyTarget = isExternal ? ' target="_blank" rel="noopener"' : "";
  const chips = [job.location, job.type, job.posted ? `Posted ${formatDate(job.posted)}` : ""]
    .filter(Boolean)
    .map(c => `<span class="detail-chip">${escapeHtml(c)}</span>`)
    .join("");
  const sourceHtml = job.source === "Adzuna"
    ? `<p><small>Listing via <a href="https://www.adzuna.com" target="_blank" rel="noopener">Adzuna</a></small></p>`
    : (job.source ? `<p><small>Listing via ${escapeHtml(job.source)}</small></p>` : "");

  return `
    <h2>${escapeHtml(job.title)}</h2>
    <div class="detail-company">${escapeHtml(job.company)}</div>
    <div class="detail-meta">${chips}</div>
    <div class="detail-actions">
      <a href="${escapeHtml(job.apply_url)}" class="apply-button"${applyTarget}>Apply Now</a>
      ${job.view_all_url ? `<a href="${escapeHtml(job.view_all_url)}" class="view-all-button">View All Jobs</a>` : ""}
    </div>
    <p>${descriptionHtml}</p>
    <div class="detail-actions">
      <a href="${escapeHtml(job.apply_url)}" class="apply-button"${applyTarget}>Apply Now</a>
    </div>
    ${sourceHtml}`;
}

function selectJob(index) {
  const job = currentPageJobs[index];
  if (!job) return;
  selectedIndex = index;
  document.querySelectorAll(".jobs-list .accordion").forEach(card => {
    card.classList.toggle("selected", parseInt(card.dataset.index, 10) === index);
  });
  const detail = document.getElementById("jobDetail");
  if (detail) {
    detail.innerHTML = jobDetailHtml(job);
    detail.scrollTop = 0;
  }
}

function pageList(totalPages, current) {
  const pages = new Set([1, totalPages, current - 1, current, current + 1]);
  return [...pages].filter(p => p >= 1 && p <= totalPages).sort((a, b) => a - b);
}

function renderPagination(totalPages, current, onPage) {
  const el = document.getElementById("pagination");
  if (!el) return;
  if (totalPages <= 1) { el.innerHTML = ""; return; }

  let html = `<button type="button" class="page-btn" data-page="${current - 1}" ${current === 1 ? 'disabled' : ''}>&laquo; Prev</button>`;
  let prev = 0;
  for (const p of pageList(totalPages, current)) {
    if (p - prev > 1) html += `<span class="page-ellipsis">&hellip;</span>`;
    html += `<button type="button" class="page-btn${p === current ? ' active' : ''}" data-page="${p}">${p}</button>`;
    prev = p;
  }
  html += `<button type="button" class="page-btn" data-page="${current + 1}" ${current === totalPages ? 'disabled' : ''}>Next &raquo;</button>`;
  el.innerHTML = html;
  el.querySelectorAll('.page-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      const page = parseInt(btn.dataset.page, 10);
      if (!isNaN(page) && page >= 1 && page <= totalPages) onPage(page);
    });
  });
}

function render(jobs, state, onPage) {
  const results = document.getElementById("results");
  const countEl = document.getElementById("resultsCount");
  const totalPages = Math.max(1, Math.ceil(jobs.length / PER_PAGE));
  const page = Math.min(state.page, totalPages);
  const pageJobs = jobs.slice((page - 1) * PER_PAGE, page * PER_PAGE);

  if (countEl) {
    countEl.textContent = jobs.length === 0
      ? "No jobs found — try clearing a filter."
      : `${jobs.length} job${jobs.length === 1 ? '' : 's'} found · Page ${page} of ${totalPages}`;
  }

  if (!results) return;
  if (pageJobs.length === 0) {
    results.innerHTML = `<p>No jobs match your search. Try a different keyword or clear the filters below.</p>
      <p><button type="button" class="btn-clear" id="emptyClear">Clear all filters</button></p>`;
    const btn = document.getElementById("emptyClear");
    if (btn) btn.addEventListener("click", () => onPage(1, true));
    renderPagination(totalPages, page, onPage);
    return;
  }

  currentPageJobs = pageJobs;
  results.innerHTML = `<div class="jobs-split">
      <div class="jobs-list">${pageJobs.map(jobCardHtml).join("")}</div>
      <div class="job-detail" id="jobDetail" aria-live="polite"></div>
    </div>`;
  results.querySelectorAll(".accordion-header").forEach(header => {
    header.addEventListener("click", () => {
      if (DESKTOP_SPLIT.matches) {
        // Desktop: description opens in the right-hand pane
        selectJob(parseInt(header.dataset.index, 10));
      } else {
        // Mobile: tap to expand/collapse inline, as before
        header.nextElementSibling.classList.toggle("open");
      }
    });
  });
  // Pre-select the first job so the detail pane is never empty on desktop
  selectJob(0);
  renderPagination(totalPages, page, onPage);
}

function fillSelect(select, options, allLabel) {
  if (!select) return;
  const current = select.value;
  select.innerHTML = `<option value="">${allLabel}</option>` +
    options.map(o => `<option value="${escapeHtml(o.value)}">${escapeHtml(o.label)}</option>`).join("");
  if (options.some(o => o.value === current)) select.value = current;
}

async function initSearch() {
  const jobs = await loadJobs();
  const state = readStateFromUrl();

  const els = {
    search: document.getElementById("search"),
    role: document.getElementById("roleFilter"),
    county: document.getElementById("countyFilter"),
    type: document.getElementById("typeFilter"),
    date: document.getElementById("dateFilter"),
    sort: document.getElementById("sortSelect"),
    clear: document.getElementById("clearFilters"),
  };

  fillSelect(els.role, ROLES, "All roles");
  fillSelect(els.county, COUNTIES.map(c => ({ value: c, label: c === 'Other' ? 'Other / Los Angeles area' : `${c} County` })), "All counties");
  fillSelect(els.type, deriveTypeOptions(jobs).map(t => ({ value: t, label: t })), "All job types");

  // Restore state from the URL into the controls
  if (els.search) els.search.value = state.q;
  if (els.role) els.role.value = state.role;
  if (els.county) els.county.value = state.county;
  if (els.type) els.type.value = state.type;
  if (els.date) els.date.value = state.days;
  if (els.sort) els.sort.value = state.sort;

  function refresh(resetPage) {
    if (resetPage) state.page = 1;
    writeStateToUrl(state);
    render(applyFilters(jobs, state), state, goToPage);
  }

  function goToPage(page, clearAll) {
    if (clearAll) {
      state.q = ''; state.role = ''; state.county = ''; state.type = ''; state.days = ''; state.sort = 'newest';
      if (els.search) els.search.value = '';
      if (els.role) els.role.value = '';
      if (els.county) els.county.value = '';
      if (els.type) els.type.value = '';
      if (els.date) els.date.value = '';
      if (els.sort) els.sort.value = 'newest';
      state.page = 1;
    } else {
      state.page = page;
    }
    writeStateToUrl(state);
    render(applyFilters(jobs, state), state, goToPage);
    const results = document.getElementById("results");
    if (results && !clearAll) results.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  let debounce = null;
  if (els.search) els.search.addEventListener("input", () => {
    clearTimeout(debounce);
    debounce = setTimeout(() => { state.q = els.search.value.trim(); refresh(true); }, 250);
  });
  if (els.role) els.role.addEventListener("change", () => { state.role = els.role.value; refresh(true); });
  if (els.county) els.county.addEventListener("change", () => { state.county = els.county.value; refresh(true); });
  if (els.type) els.type.addEventListener("change", () => { state.type = els.type.value; refresh(true); });
  if (els.date) els.date.addEventListener("change", () => { state.days = els.date.value; refresh(true); });
  if (els.sort) els.sort.addEventListener("change", () => { state.sort = els.sort.value; refresh(true); });
  if (els.clear) els.clear.addEventListener("click", () => goToPage(1, true));

  refresh(false);
}

document.addEventListener("DOMContentLoaded", initSearch);
