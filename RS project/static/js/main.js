const formatCurrency = (num) => {
    return new Intl.NumberFormat('en-IN', {
        style: 'currency',
        currency: 'INR',
        maximumFractionDigits: 0
    }).format(num);
};

// State
let currentFilters = {
    budget_max: 5000000,
    fuel_type: 'All',
    transmission: 'All',
    body_type: 'All',
    brand: 'All',
    seats: 'All',
    search: ''
};

// Check for personalized preferences from the server
if (window.USER_PREFERENCES) {
    currentFilters = { ...currentFilters, ...window.USER_PREFERENCES };
}


document.addEventListener('DOMContentLoaded', () => {
    // Initial fetches
    fetchOptions();
    fetchRecommendations();

    // Budget slider
    const budgetRange = document.getElementById('budgetRange');
    const budgetValue = document.getElementById('budgetValue');
    
    // Set initial UI values from currentFilters (handles personalization)
    budgetRange.value = currentFilters.budget_max;
    budgetValue.innerText = new Intl.NumberFormat('en-IN').format(currentFilters.budget_max);
    
    budgetRange.addEventListener('input', (e) => {
        let val = parseInt(e.target.value);
        budgetValue.innerText = new Intl.NumberFormat('en-IN').format(val);
        currentFilters.budget_max = val;
    });

    // Option groups
    setupButtonGroup('transmissionGroup', 'transmission');
    setupButtonGroup('seatsGroup', 'seats');

    // Search bar
    const searchInput = document.getElementById('searchInput');
    searchInput.addEventListener('input', (e) => {
        currentFilters.search = e.target.value;
        // Debounce search to avoid too many API calls
        clearTimeout(window.searchTimeout);
        window.searchTimeout = setTimeout(fetchRecommendations, 300);
    });

    // Selects
    document.getElementById('fuelType').addEventListener('change', (e) => { currentFilters.fuel_type = e.target.value; });
    document.getElementById('bodyType').addEventListener('change', (e) => { currentFilters.body_type = e.target.value; });
    document.getElementById('brand').addEventListener('change', (e) => { currentFilters.brand = e.target.value; });

    // Apply Filters
    document.getElementById('applyFilters').addEventListener('click', fetchRecommendations);

    // Reset Filters
    document.getElementById('resetFilters').addEventListener('click', () => {
        currentFilters = { budget_max: 5000000, fuel_type: 'All', transmission: 'All', body_type: 'All', brand: 'All', seats: 'All', search: '' };
        budgetRange.value = 5000000;
        budgetValue.innerText = '50,00,000';
        document.getElementById('fuelType').value = 'All';
        document.getElementById('bodyType').value = 'All';
        document.getElementById('brand').value = 'All';
        searchInput.value = '';
        
        document.querySelectorAll('.btn-option').forEach(b => b.classList.remove('active'));
        document.querySelector('#transmissionGroup [data-value="All"]').classList.add('active');
        document.querySelector('#seatsGroup [data-value="All"]').classList.add('active');
        
        fetchRecommendations();
    });

    // Modal close
    document.querySelector('.close-btn').addEventListener('click', () => {
        document.getElementById('carModal').classList.add('hidden');
    });
    
    // modal close on outside click
    window.onclick = function(event) {
        let modal = document.getElementById('carModal');
        if (event.target == modal) {
            modal.classList.add('hidden');
        }
    }
});

function setupButtonGroup(groupId, filterKey) {
    const group = document.getElementById(groupId);
    group.addEventListener('click', (e) => {
        if(e.target.classList.contains('btn-option')) {
            group.querySelectorAll('.btn-option').forEach(b => b.classList.remove('active'));
            e.target.classList.add('active');
            currentFilters[filterKey] = e.target.dataset.value;
        }
    });
}

async function fetchOptions() {
    try {
        const res = await fetch('/api/options');
        const data = await res.json();
        
        const brandSelect = document.getElementById('brand');
        data.brands.forEach(b => {
            brandSelect.innerHTML += `<option value="${b}">${b}</option>`;
        });

        const bodySelect = document.getElementById('bodyType');
        data.body_types.forEach(b => {
            bodySelect.innerHTML += `<option value="${b}">${b}</option>`;
        });

        // Populate search suggestions
        const datalist = document.getElementById('carSuggestions');
        if (data.models) {
            data.models.forEach(m => {
                datalist.innerHTML += `<option value="${m}">`;
            });
        }
        data.brands.forEach(b => {
            datalist.innerHTML += `<option value="${b}">`;
        });

        // Sync UI after options are loaded
        syncUI();
    } catch(e) {
        console.error('Failed to load options', e);
    }
}

async function fetchRecommendations() {
    const grid = document.getElementById('carGrid');
    const loading = document.getElementById('loading');
    
    grid.innerHTML = '';
    loading.classList.remove('hidden');

    try {
        const res = await fetch('/api/recommend', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(currentFilters)
        });
        const json = await res.json();
        
        loading.classList.add('hidden');
        renderCars(json.data);
    } catch(e) {
        loading.classList.add('hidden');
        grid.innerHTML = '<p>Error loading recommendations.</p>';
    }
}

function renderCars(cars) {
    const grid = document.getElementById('carGrid');
    if(!cars || cars.length === 0) {
        grid.innerHTML = '<div style="grid-column: 1/-1; text-align: center; padding: 3rem; color: #64748b;">No cars found matching your criteria. Try adjusting the filters.</div>';
        return;
    }

    cars.forEach(car => {
        const card = document.createElement('div');
        card.className = 'car-card';
        card.innerHTML = `
            <div class="car-details">
                <div class="car-brand">${car.brand}</div>
                <h3 class="car-name">${car.car_name}</h3>
                <div class="car-price">${formatCurrency(car.price)}</div>
                <div class="car-specs">
                    <div class="spec-item"><i class="fa-solid fa-gas-pump"></i> ${car.fuel_type}</div>
                    <div class="spec-item"><i class="fa-solid fa-gear"></i> ${car.transmission}</div>
                    <div class="spec-item"><i class="fa-solid fa-road"></i> ${car.mileage} kmpl</div>
                    <div class="spec-item"><i class="fa-solid fa-car"></i> ${car.body_type}</div>
                </div>
                <button class="btn btn-outline w-100" onclick="viewCar(${car.id})">View Details</button>
            </div>
        `;
        grid.appendChild(card);
    });
}

window.viewCar = async function(id) {
    const modal = document.getElementById('carModal');
    const modalBody = document.getElementById('modalBody');
    modalBody.innerHTML = '<div class="loading-state"><i class="fa-solid fa-spinner fa-spin"></i></div>';
    modal.classList.remove('hidden');

    try {
        const res = await fetch(`/api/cars/${id}`);
        const data = await res.json();
        const car = data.car;
        const similar = data.similar_cars;

        let similarHTML = '';
        if(similar && similar.length > 0) {
            similarHTML = `
                <div class="similar-cars-section">
                    <h3>Similar Cars You Might Like</h3>
                    <div class="similar-cars-grid">
                        ${similar.map(s => `
                            <div class="similar-car-card" onclick="viewCar(${s.id})">
                                <h4>${s.car_name}</h4>
                                <div style="color: var(--primary); font-weight:600">${formatCurrency(s.price)}</div>
                                <div style="font-size:0.8rem; color:var(--text-light)">${s.fuel_type} • ${s.transmission}</div>
                            </div>
                        `).join('')}
                    </div>
                </div>
            `;
        }

        modalBody.innerHTML = `
            <div class="modal-grid">
                <div class="modal-info">
                    <div style="text-transform: uppercase; letter-spacing: 1px; color: var(--text-light); font-size: 0.9rem;">${car.brand}</div>
                    <h2>${car.car_name}</h2>
                    <div class="price">${formatCurrency(car.price)}</div>
                    
                    <div class="modal-specs">
                        <div class="spec-item"><i class="fa-solid fa-gas-pump"></i> <strong>Fuel:</strong> ${car.fuel_type}</div>
                        <div class="spec-item"><i class="fa-solid fa-gear"></i> <strong>Transmission:</strong> ${car.transmission}</div>
                        <div class="spec-item"><i class="fa-solid fa-road"></i> <strong>Mileage:</strong> ${car.mileage} km/l</div>
                        <div class="spec-item"><i class="fa-solid fa-car"></i> <strong>Body Type:</strong> ${car.body_type}</div>
                        <div class="spec-item"><i class="fa-solid fa-users"></i> <strong>Seats:</strong> ${car.seats}</div>
                        <div class="spec-item"><i class="fa-solid fa-gauge-high"></i> <strong>Engine:</strong> ${car.engine > 0 ? car.engine + ' cc' : 'N/A'}</div>
                    </div>
                    
                    <button class="btn btn-primary w-100" style="padding: 1rem; font-size: 1.1rem;">Check Offers / Connect Dealer</button>
                </div>
            </div>
            ${similarHTML}
        `;

    } catch(e) {
        modalBody.innerHTML = '<p>Error loading details.</p>';
    }
}

function syncUI() {
    // Sync dropdowns with currentFilters (for personalization)
    if(document.getElementById('fuelType')) document.getElementById('fuelType').value = currentFilters.fuel_type;
    if(document.getElementById('bodyType')) document.getElementById('bodyType').value = currentFilters.body_type;
    if(document.getElementById('brand')) document.getElementById('brand').value = currentFilters.brand;
    
    // Sync button groups
    ['transmissionGroup', 'seatsGroup'].forEach(groupId => {
        const group = document.getElementById(groupId);
        if(!group) return;
        const filterKey = groupId === 'transmissionGroup' ? 'transmission' : 'seats';
        group.querySelectorAll('.btn-option').forEach(btn => {
            if (btn.dataset.value === currentFilters[filterKey].toString()) {
                btn.classList.add('active');
            } else {
                btn.classList.remove('active');
            }
        });
    });
}
