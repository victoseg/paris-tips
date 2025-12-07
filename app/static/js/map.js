// global variables

let map;
let markers = [];
let allPlaces = [];
let allUsers = [];
let currentUser = null;
let authToken = null;
let selectedPosition = null;

const PARIS_CENTER = [48.8566, 2.3522];

const TYPE_COLORS = {
    bar: '#f59e0b',
    restaurant: '#ef4444',
    club: '#a855f7',
    cafe: '#8b5cf6',
    culturel: '#3b82f6',
    autre: '#6b7280'
};

const TYPE_EMOJI = {
    bar: '🍺',
    restaurant: '🍽️',
    club: '🎵',
    cafe: '☕',
    culturel: '🎨',
    autre: '📍'
};

// initialization

document.addEventListener('DOMContentLoaded', function() {
    loadTokenFromStorage();
    initMap();
    loadPlaces();
    loadUsers();
    updateRatingDisplay();
    
    if (authToken) {
        loadCurrentUser();
    }
});

function initMap() {
    map = L.map('map').setView(PARIS_CENTER, 13);
    
    // openstreetmap tile layer
    L.tileLayer('https://{s}.tile.openstreetmap.fr/hot/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap contributors',
        maxZoom: 20
    }).addTo(map);
    
    map.on('click', function(e) {
        if (currentUser) {
            selectedPosition = e.latlng;
            openModal();
        } else {
            alert('Veuillez vous connecter pour ajouter un lieu');
        }
    });
}

// places management

async function loadUsers() {
    try {
        const response = await fetch('/api/users');
        const data = await response.json();
        
        if (data.success) {
            allUsers = data.data;
            updateUserFilter();
        }
    } catch (error) {
        console.error('Error loading users:', error);
    }
}

function updateUserFilter() {
    const filterUser = document.getElementById('filter-user');
    filterUser.innerHTML = '<option value="">Tous les utilisateurs</option>';
    
    allUsers.forEach(user => {
        const option = document.createElement('option');
        option.value = user.id;
        option.textContent = user.name;
        filterUser.appendChild(option);
    });
}

async function loadPlaces() {
    try {
        const response = await fetch('/api/places');
        const data = await response.json();
        
        if (data.success) {
            allPlaces = data.data;
            displayPlaces(allPlaces);
            updateStats();
        }
    } catch (error) {
        console.error('Error loading places:', error);
    }
}

function displayPlaces(places) {
    // remove old markers
    markers.forEach(marker => map.removeLayer(marker));
    markers = [];
    
    // add new markers
    places.forEach(place => {
        const marker = createMarker(place);
        markers.push(marker);
    });
}

function createMarker(place) {
    // determine how to display avatar
    let avatarDisplay;
    if (place.creator_avatar && place.creator_avatar.startsWith('/uploads')) {
        // uploaded image
        avatarDisplay = `<img src="${place.creator_avatar}" style="width:100%;height:100%;border-radius:50%;object-fit:cover;">`;
    } else {
        // emoji or default
        avatarDisplay = place.creator_avatar || '👤';
    }
    
    // create custom icon
    const icon = L.divIcon({
        html: `
            <div style="
                width: 40px;
                height: 40px;
                background: ${TYPE_COLORS[place.type]};
                border: 3px solid white;
                border-radius: 50%;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 20px;
                box-shadow: 0 2px 8px rgba(0,0,0,0.3);
                overflow: hidden;
            ">
                ${avatarDisplay}
            </div>
        `,
        className: 'custom-marker',
        iconSize: [40, 40],
        iconAnchor: [20, 40]
    });
    
    // create marker
    const marker = L.marker([place.latitude, place.longitude], { icon: icon })
        .addTo(map);
    
    // popup
    const stars = '★'.repeat(place.rating) + '☆'.repeat(5 - place.rating);
    
    marker.bindPopup(`
        <div style="min-width: 200px;">
            <h3 style="margin: 0 0 10px 0; font-size: 16px;">${place.name}</h3>
            <div style="color: #fbbf24; font-size: 18px; margin-bottom: 8px;">${stars}</div>
            <p style="margin: 5px 0; color: #6b7280; font-size: 14px;">
                ${TYPE_EMOJI[place.type]} ${place.type}
            </p>
            <p style="margin: 5px 0; font-size: 13px; color: #374151;">
                📍 ${place.address}
            </p>
            ${place.comment ? `<p style="margin: 10px 0; font-style: italic; font-size: 13px;">"${place.comment}"</p>` : ''}
            <hr style="margin: 10px 0; border: none; border-top: 1px solid #e5e7eb;">
            <p style="margin: 5px 0; font-size: 12px; color: #6b7280;">
                Par ${place.creator_name}
            </p>
        </div>
    `);
    
    return marker;
}

// add place modal

function openModal() {
    document.getElementById('place-modal').style.display = 'flex';
    document.getElementById('place-address').value = 'Recherche d\'adresse...';
    
    // reverse geocoding (coordinates to address)
    reverseGeocode(selectedPosition.lat, selectedPosition.lng);
}

function closeModal() {
    document.getElementById('place-modal').style.display = 'none';
    document.getElementById('place-name').value = '';
    document.getElementById('place-address').value = '';
    document.getElementById('place-comment').value = '';
    document.getElementById('place-rating').value = 5;
    updateModalRating();
}

async function reverseGeocode(lat, lng) {
    try {
        const response = await fetch(
            `https://nominatim.openstreetmap.org/reverse?format=json&lat=${lat}&lon=${lng}`
        );
        const data = await response.json();
        document.getElementById('place-address').value = data.display_name || 'Adresse non trouvée';
    } catch (error) {
        document.getElementById('place-address').value = `${lat.toFixed(4)}, ${lng.toFixed(4)}`;
    }
}

async function savePlace() {
    if (!currentUser || !authToken) {
        alert('Vous devez être connecté pour ajouter un lieu');
        return;
    }
    
    const name = document.getElementById('place-name').value.trim();
    const address = document.getElementById('place-address').value.trim();
    const type = document.getElementById('place-type').value;
    const rating = parseInt(document.getElementById('place-rating').value);
    const comment = document.getElementById('place-comment').value.trim();
    
    if (!name) {
        alert('Le nom est requis');
        return;
    }
    
    const placeData = {
        name: name,
        address: address,
        latitude: selectedPosition.lat,
        longitude: selectedPosition.lng,
        type: type,
        rating: rating,
        comment: comment,
        created_by: currentUser.id
    };
    
    try {
        const response = await fetch('/api/places', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${authToken}`
            },
            body: JSON.stringify(placeData)
        });
        
        const data = await response.json();
        
        if (data.success) {
            alert('Lieu ajouté !');
            closeModal();
            await loadPlaces();
        } else {
            alert('Erreur: ' + data.error);
        }
    } catch (error) {
        console.error('Error creating place:', error);
        alert('Erreur lors de la création');
    }
}

function updateModalRating() {
    const rating = document.getElementById('place-rating').value;
    document.getElementById('modal-rating-value').textContent = rating;
    const stars = '★'.repeat(rating) + '☆'.repeat(5 - rating);
    document.getElementById('modal-stars').textContent = stars;
}

// filters

function toggleFilters() {
    const content = document.getElementById('filters-content');
    const icon = document.getElementById('filter-toggle-icon');
    
    if (content.style.display === 'none') {
        content.style.display = 'block';
        icon.textContent = '▼';
    } else {
        content.style.display = 'none';
        icon.textContent = '▶';
    }
}

function applyFilters() {
    const type = document.getElementById('filter-type').value;
    const minRating = parseInt(document.getElementById('filter-rating').value);
    const userId = document.getElementById('filter-user').value;
    
    let filtered = allPlaces;
    
    if (type) {
        filtered = filtered.filter(p => p.type === type);
    }
    
    if (minRating > 1) {
        filtered = filtered.filter(p => p.rating >= minRating);
    }
    
    if (userId) {
        filtered = filtered.filter(p => p.created_by === parseInt(userId));
    }
    
    displayPlaces(filtered);
    updateStats(filtered.length);
}

function resetFilters() {
    document.getElementById('filter-type').value = '';
    document.getElementById('filter-rating').value = 1;
    document.getElementById('filter-user').value = '';
    updateRatingDisplay();
    displayPlaces(allPlaces);
    updateStats();
}

function updateRatingDisplay() {
    const rating = document.getElementById('filter-rating').value;
    document.getElementById('rating-value').textContent = rating;
    const stars = '★'.repeat(rating) + '☆'.repeat(5 - rating);
    document.getElementById('stars-display').textContent = stars;
}

function updateStats(filteredCount) {
    // stats panel removed, but keep function for compatibility
    console.log('Total:', allPlaces.length, 'Filtered:', filteredCount !== undefined ? filteredCount : allPlaces.length);
}

// address search

let searchTimeout;

function searchAddress() {
    const query = document.getElementById('search-input').value.trim();
    
    clearTimeout(searchTimeout);
    
    if (query.length < 3) {
        document.getElementById('search-results').innerHTML = '';
        return;
    }
    
    searchTimeout = setTimeout(async () => {
        try {
            const response = await fetch(
                `https://nominatim.openstreetmap.org/search?format=json&q=${encodeURIComponent(query + ' Paris')}&limit=5`
            );
            const results = await response.json();
            
            displaySearchResults(results);
        } catch (error) {
            console.error('Search error:', error);
        }
    }, 500);
}

function displaySearchResults(results) {
    const container = document.getElementById('search-results');
    
    if (results.length === 0) {
        container.innerHTML = '<div class="search-result-item">Aucun résultat</div>';
        return;
    }
    
    container.innerHTML = results.map(result => `
        <div class="search-result-item" onclick="selectSearchResult(${result.lat}, ${result.lon}, '${result.display_name.replace(/'/g, "\\'")}')">
            📍 ${result.display_name}
        </div>
    `).join('');
}

function selectSearchResult(lat, lon, address) {
    map.setView([lat, lon], 16);
    
    if (currentUser) {
        // if logged in: open modal directly
        selectedPosition = { lat: lat, lng: lon };
        openModal();
        document.getElementById('place-address').value = address;
    } else {
        // if not logged in: show message and temporary marker
        alert('Connectez-vous pour ajouter ce lieu à votre carte !\n\n' + address);
        
        // add temporary red marker
        const tempMarker = L.marker([lat, lon], {
            icon: L.divIcon({
                html: `<div style="
                    width: 40px;
                    height: 40px;
                    background: #ef4444;
                    border: 3px solid white;
                    border-radius: 50%;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    font-size: 20px;
                    box-shadow: 0 2px 8px rgba(0,0,0,0.3);
                ">📍</div>`,
                className: 'temp-marker',
                iconSize: [40, 40],
                iconAnchor: [20, 40]
            })
        }).addTo(map);
        
        // remove marker after 5 seconds
        setTimeout(() => {
            map.removeLayer(tempMarker);
        }, 5000);
    }
    
    document.getElementById('search-input').value = '';
    document.getElementById('search-results').innerHTML = '';
}

// authentication

function loadTokenFromStorage() {
    authToken = localStorage.getItem('authToken');
}

function saveTokenToStorage(token) {
    authToken = token;
    localStorage.setItem('authToken', token);
}

function removeTokenFromStorage() {
    authToken = null;
    localStorage.removeItem('authToken');
}

// view management

function showLoginForm() {
    document.getElementById('auth-initial-view').style.display = 'none';
    document.getElementById('logged-in-view').style.display = 'none';
    document.getElementById('register-view').style.display = 'none';
    document.getElementById('forgot-password-view').style.display = 'none';
    document.getElementById('login-view').style.display = 'block';
}

function showRegisterForm() {
    document.getElementById('auth-initial-view').style.display = 'none';
    document.getElementById('logged-in-view').style.display = 'none';
    document.getElementById('login-view').style.display = 'none';
    document.getElementById('forgot-password-view').style.display = 'none';
    document.getElementById('register-view').style.display = 'block';
}

function showForgotPasswordForm() {
    document.getElementById('auth-initial-view').style.display = 'none';
    document.getElementById('logged-in-view').style.display = 'none';
    document.getElementById('login-view').style.display = 'none';
    document.getElementById('register-view').style.display = 'none';
    document.getElementById('forgot-password-view').style.display = 'block';
}

function backToLoginForm() {
    showLoginForm();
    document.getElementById('forgot-email').value = '';
}

function backToInitial() {
    document.getElementById('auth-initial-view').style.display = 'block';
    document.getElementById('logged-in-view').style.display = 'none';
    document.getElementById('login-view').style.display = 'none';
    document.getElementById('register-view').style.display = 'none';
    document.getElementById('forgot-password-view').style.display = 'none';
    
    // clear fields
    document.getElementById('login-email').value = '';
    document.getElementById('login-password').value = '';
    document.getElementById('register-name').value = '';
    document.getElementById('register-email').value = '';
    document.getElementById('register-password').value = '';
    document.getElementById('forgot-email').value = '';
}

async function sendResetEmail() {
    const email = document.getElementById('forgot-email').value.trim();
    
    if (!email) {
        alert('Veuillez entrer votre email');
        return;
    }
    
    try {
        const response = await fetch('/api/auth/forgot-password', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ email })
        });
        
        const data = await response.json();
        
        if (data.success) {
            alert(data.message + '\n\nVérifiez votre boîte mail (et vos spams) !');
            backToLoginForm();
        } else {
            alert('Erreur: ' + data.error);
        }
    } catch (error) {
        console.error('Error:', error);
        alert('Erreur lors de l\'envoi');
    }
}

function showLoginView() {
    // used when logging out
    document.getElementById('auth-initial-view').style.display = 'block';
    document.getElementById('logged-in-view').style.display = 'none';
    document.getElementById('login-view').style.display = 'none';
    document.getElementById('register-view').style.display = 'none';
}

function showLoggedInView() {
    document.getElementById('auth-initial-view').style.display = 'none';
    document.getElementById('logged-in-view').style.display = 'block';
    document.getElementById('login-view').style.display = 'none';
    document.getElementById('register-view').style.display = 'none';
    
    // display user info
    document.getElementById('user-name-display').textContent = currentUser.name;
    document.getElementById('user-email-display').textContent = currentUser.email;
    
    const avatarDisplay = document.getElementById('user-avatar-display');
    if (currentUser.avatar_url && currentUser.avatar_url.startsWith('/uploads')) {
        avatarDisplay.innerHTML = `<img src="${currentUser.avatar_url}" style="width:100%;height:100%;object-fit:cover;border-radius:50%;">`;
    } else {
        avatarDisplay.textContent = currentUser.avatar_url || '👤';
    }
}

async function login() {
    const email = document.getElementById('login-email').value.trim();
    const password = document.getElementById('login-password').value;
    
    if (!email || !password) {
        alert('Veuillez remplir tous les champs');
        return;
    }
    
    try {
        const response = await fetch('/api/auth/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ email, password })
        });
        
        const data = await response.json();
        
        if (data.success) {
            saveTokenToStorage(data.token);
            currentUser = data.user;
            showLoggedInView();
            await loadPlaces();
            alert('Connexion réussie !');
        } else {
            alert('Erreur: ' + data.error);
        }
    } catch (error) {
        console.error('Login error:', error);
        alert('Erreur lors de la connexion');
    }
}

async function register() {
    const name = document.getElementById('register-name').value.trim();
    const email = document.getElementById('register-email').value.trim();
    const password = document.getElementById('register-password').value;
    const avatarFile = document.getElementById('register-avatar').files[0];
    
    if (!name || !email || !password) {
        alert('Veuillez remplir tous les champs obligatoires');
        return;
    }
    
    if (password.length < 8) {
        alert('Le mot de passe doit contenir au moins 8 caractères');
        return;
    }
    
    try {
        const response = await fetch('/api/auth/register', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ name, email, password })
        });
        
        const data = await response.json();
        
        if (data.success) {
            saveTokenToStorage(data.token);
            currentUser = data.user;
            showLoggedInView();
            await loadPlaces();
            alert('Compte créé avec succès !');
        } else {
            alert('Erreur: ' + data.error);
        }
    } catch (error) {
        console.error('Registration error:', error);
        alert('Erreur lors de l\'inscription');
    }
}

async function loadCurrentUser() {
    if (!authToken) return;
    
    try {
        const response = await fetch('/api/auth/me', {
            headers: {
                'Authorization': `Bearer ${authToken}`
            }
        });
        
        const data = await response.json();
        
        if (data.success) {
            currentUser = data.data;
            showLoggedInView();
        } else {
            // invalid token, logout
            logout();
        }
    } catch (error) {
        console.error('Error loading profile:', error);
        logout();
    }
}

function logout() {
    removeTokenFromStorage();
    currentUser = null;
    showLoginView();
    alert('Déconnexion réussie');
}