/* ====================================================
   TELUGU WEB MEDIA - FRONTEND SCRIPTS
   ==================================================== */

document.addEventListener('DOMContentLoaded', function () {

    // ============================================================
    // MOBILE NAVIGATION TOGGLE
    // ============================================================
    const mobileToggle = document.querySelector('.mobile-toggle');
    const navMenu = document.querySelector('.nav-menu');
    const navClose = document.querySelector('.nav-close');
    const navOverlay = document.querySelector('.mobile-nav-overlay');

    function openMobileNav() {
        navMenu.classList.add('active');
        if (navOverlay) navOverlay.classList.add('active');
        document.body.classList.add('nav-open');
    }

    function closeMobileNav() {
        navMenu.classList.remove('active');
        if (navOverlay) navOverlay.classList.remove('active');
        document.body.classList.remove('nav-open');
    }

    if (mobileToggle) {
        mobileToggle.addEventListener('click', openMobileNav);
    }

    if (navClose) {
        navClose.addEventListener('click', closeMobileNav);
    }

    if (navOverlay) {
        navOverlay.addEventListener('click', closeMobileNav);
    }

    // ============================================================
    // BACK TO TOP BUTTON
    // ============================================================
    const backToTop = document.querySelector('.back-to-top');

    window.addEventListener('scroll', function () {
        if (window.pageYOffset > 300) {
            backToTop.classList.add('visible');
        } else {
            backToTop.classList.remove('visible');
        }
    });

    if (backToTop) {
        backToTop.addEventListener('click', function () {
            window.scrollTo({
                top: 0,
                behavior: 'smooth'
            });
        });
    }

    // ============================================================
    // NEWSLETTER FORM
    // ============================================================
    const newsletterForm = document.getElementById('newsletterForm');
    if (newsletterForm) {
        newsletterForm.addEventListener('submit', function (e) {
            e.preventDefault();
            const emailInput = this.querySelector('input[type="email"]');
            const messageDiv = document.getElementById('newsletterMessage');
            const email = emailInput.value.trim();

            if (!email) return;

            const formData = new FormData();
            formData.append('email', email);

            fetch('/page/newsletter/subscribe/', {
                method: 'POST',
                body: formData,
            })
            .then(r => r.json())
            .then(data => {
                messageDiv.innerHTML = `<small style="color: ${data.success ? '#28a745' : '#ff6b6b'};">${data.message}</small>`;
                if (data.success) {
                    emailInput.value = '';
                    setTimeout(() => messageDiv.innerHTML = '', 5000);
                }
            });
        });
    }

    // ============================================================
    // SEARCH FORMS
    // ============================================================
    const searchForms = document.querySelectorAll('form[role="search"]');
    searchForms.forEach(form => {
        form.addEventListener('submit', function (e) {
            const input = this.querySelector('input[name="q"]');
            if (!input || !input.value.trim()) {
                e.preventDefault();
                input.focus();
            }
        });
    });

    // ============================================================
    // AD IMPRESSION TRACKING
    // ============================================================
    const ads = document.querySelectorAll('[data-ad-id]');

    if (ads.length > 0 && 'IntersectionObserver' in window) {
        const adObserver = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const adId = entry.target.dataset.adId;
                    const tracked = entry.target.dataset.tracked;

                    if (!tracked) {
                        entry.target.dataset.tracked = 'true';

                        // Send impression tracking
                        fetch(`/dashboard/advertisements/impression/${adId}/`, {
                            method: 'POST',
                            headers: {
                                'X-CSRFToken': getCookie('csrftoken'),
                            }
                        }).catch(() => { /* silent fail */ });
                    }
                }
            });
        }, { threshold: 0.5 });

        ads.forEach(ad => adObserver.observe(ad));
    }

    // ============================================================
    // LAZY LOAD IMAGES
    // ============================================================
    if ('loading' in HTMLImageElement.prototype) {
        // Native lazy loading is supported
        const lazyImages = document.querySelectorAll('img[loading="lazy"]');
        lazyImages.forEach(img => {
            if (img.dataset.src) {
                img.src = img.dataset.src;
            }
        });
    }
});

// ============================================================
// HELPER: Get CSRF Token
// ============================================================
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

// ============================================================
// SEARCH AUTOCOMPLETE
// ============================================================
const searchInput = document.getElementById('navSearchInput');
const suggestionsDropdown = document.getElementById('searchSuggestions');
let searchTimeout = null;

if (searchInput && suggestionsDropdown) {
    searchInput.addEventListener('input', function() {
        const query = this.value.trim();

        clearTimeout(searchTimeout);

        if (query.length < 2) {
            suggestionsDropdown.classList.remove('show');
            return;
        }

        // Debounce - wait 300ms before searching
        searchTimeout = setTimeout(() => {
            fetch(`/search-suggestions/?q=${encodeURIComponent(query)}`)
                .then(r => r.json())
                .then(data => renderSuggestions(data.suggestions))
                .catch(() => {
                    suggestionsDropdown.classList.remove('show');
                });
        }, 300);
    });

    // Hide on click outside
    document.addEventListener('click', function(e) {
        if (!searchInput.contains(e.target) && !suggestionsDropdown.contains(e.target)) {
            suggestionsDropdown.classList.remove('show');
        }
    });

    // Show on focus if has value
    searchInput.addEventListener('focus', function() {
        if (this.value.trim().length >= 2 && suggestionsDropdown.children.length > 0) {
            suggestionsDropdown.classList.add('show');
        }
    });
}

function renderSuggestions(suggestions) {
    if (!suggestionsDropdown) return;

    const hasArticles = suggestions.articles && suggestions.articles.length > 0;
    const hasCategories = suggestions.categories && suggestions.categories.length > 0;
    const hasTags = suggestions.tags && suggestions.tags.length > 0;

    if (!hasArticles && !hasCategories && !hasTags) {
        suggestionsDropdown.innerHTML = '<div class="suggestion-empty">No results found</div>';
        suggestionsDropdown.classList.add('show');
        return;
    }

    let html = '';

    // Articles
    if (hasArticles) {
        html += '<div class="suggestion-section">';
        html += '<div class="suggestion-section-title">📰 Articles</div>';
        suggestions.articles.forEach(article => {
            html += `
                <a href="${article.url}" class="suggestion-item">
                    ${article.image ? `<img src="${article.image}" class="suggestion-item-img">` : '<div class="suggestion-item-img"></div>'}
                    <div class="suggestion-item-content">
                        <div class="suggestion-item-title">${article.title}</div>
                        <div class="suggestion-item-meta">${article.category}</div>
                    </div>
                </a>
            `;
        });
        html += '</div>';
    }

    // Categories
    if (hasCategories) {
        html += '<div class="suggestion-section">';
        html += '<div class="suggestion-section-title">📂 Categories</div>';
        suggestions.categories.forEach(cat => {
            html += `
                <a href="${cat.url}" class="suggestion-item">
                    <div class="suggestion-item-img" style="background: ${cat.color}; display: flex; align-items: center; justify-content: center; color: white;">
                        <i class="fas fa-folder"></i>
                    </div>
                    <div class="suggestion-item-content">
                        <div class="suggestion-item-title">${cat.name}</div>
                        <div class="suggestion-item-meta">Category</div>
                    </div>
                </a>
            `;
        });
        html += '</div>';
    }

    // Tags
    if (hasTags) {
        html += '<div class="suggestion-section">';
        html += '<div class="suggestion-section-title">🏷️ Tags</div>';
        suggestions.tags.forEach(tag => {
            html += `
                <a href="${tag.url}" class="suggestion-item">
                    <div class="suggestion-item-img" style="background: #6c757d; display: flex; align-items: center; justify-content: center; color: white;">
                        <i class="fas fa-hashtag"></i>
                    </div>
                    <div class="suggestion-item-content">
                        <div class="suggestion-item-title">#${tag.name}</div>
                        <div class="suggestion-item-meta">Tag</div>
                    </div>
                </a>
            `;
        });
        html += '</div>';
    }

    suggestionsDropdown.innerHTML = html;
    suggestionsDropdown.classList.add('show');
}

// ============================================================
// POPUP AD
// ============================================================
const popupAd = document.getElementById('popupAdModal');

if (popupAd) {
    // Check if popup already shown in this session
    const popupShown = sessionStorage.getItem('popupAdShown');

    if (!popupShown) {
        // Show popup after 3 seconds
        setTimeout(() => {
            popupAd.style.display = 'flex';
            sessionStorage.setItem('popupAdShown', 'true');
        }, 3000);
    }
}

function closePopupAd() {
    if (popupAd) {
        popupAd.style.display = 'none';
    }
}

// Close on overlay click
if (popupAd) {
    popupAd.addEventListener('click', function(e) {
        if (e.target.id === 'popupAdModal') {
            closePopupAd();
        }
    });
}