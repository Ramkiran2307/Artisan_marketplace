const API_BASE = "http://127.0.0.1:8000";

async function loadProducts(q = "", sort = "newest") {
    try {
        const url = new URL(`${API_BASE}/search`);
        if (q) url.searchParams.append("q", q);
        if (sort) url.searchParams.append("sort", sort);
        const res = await fetch(url.toString());
        const products = await res.json();
        const container = document.getElementById("products");
        const empty = document.getElementById("empty");
        container.innerHTML = "";
        if (!products || products.length === 0) {
            empty.textContent = "No products yet. Ask an artisan to upload or add one from the Upload page.";
            return;
        }
        empty.textContent = "";

        products.forEach(p => {
            const card = document.createElement("div");
            card.className = "card product";
            const img = p.image_url ? `<img src="${API_BASE}${p.image_url}" alt="${escapeHtml(p.product_name)}">` : "";
            
            card.innerHTML = `
                ${img}
                <h3>${escapeHtml(p.product_name || "Unnamed")}</h3>
                <div class="meta">By ${escapeHtml(p.artisan_name || "Unknown")} • ₹${Number(p.price || 0).toFixed(2)}</div>
                <p><strong>AI Story:</strong> ${escapeHtml(p.ai_description || "")}</p>
                <div class="actions">
                    <button class="promote-btn button ghost" data-product-id="${p.id}">Promote</button>
                    <button class="compare-btn button" data-product-id="${p.id}" data-product-name="${escapeHtml(p.product_name)}">Compare Prices</button>
                </div>
            `;
            container.appendChild(card);
        });
    } catch (err) {
        document.getElementById("empty").textContent = "Failed to load products: " + err.message;
    }
}

function escapeHtml(s) {
    if (!s) return "";
    return s.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;");
}

document.addEventListener("DOMContentLoaded", () => {
    const searchBox = document.getElementById("searchBox");
    const sortSelect = document.getElementById("sortSelect");
    const searchBtn = document.getElementById("searchBtn");
    const productsContainer = document.getElementById("products");
    
    const modal = document.getElementById("comparisonModal");
    const modalTitle = document.getElementById("modalTitle");
    const modalBody = document.getElementById("modalBody");
    const closeBtn = document.querySelector(".close-btn");

    searchBtn.addEventListener("click", () => {
        loadProducts(searchBox.value.trim(), sortSelect.value);
    });
    
    productsContainer.addEventListener('click', async (event) => {
        const target = event.target;
        
        if (target.classList.contains('promote-btn')) {
            const productId = target.dataset.productId;
            target.textContent = 'Generating...';
            target.disabled = true;

            try {
                const res = await fetch(`${API_BASE}/product/${productId}/promote`, { method: 'POST' });
                if (!res.ok) throw new Error('Failed to generate promotion.');
                const data = await res.json();
                alert("--- AI-Generated Promotional Post ---\n\n" + data.promo_post);
            } catch (err) {
                alert(err.message);
            } finally {
                target.textContent = 'Promote';
                target.disabled = false;
            }
        }

        if (target.classList.contains('compare-btn')) {
            const productId = target.dataset.productId;
            const productName = target.dataset.productName;
            
            modalTitle.textContent = `Price Comparison for "${productName}"`;
            modalBody.innerHTML = '<p>Fetching prices...</p>';
            modal.style.display = "block";

            try {
                const res = await fetch(`${API_BASE}/product/${productId}/compare`);
                if (!res.ok) throw new Error('Could not fetch price comparisons.');
                const prices = await res.json();
                
                let content = '<ul>';
                prices.forEach(item => {
                    const isBestPrice = item.price === prices[0].price;
                    content += `
                        <li class=${isBestPrice ? '"best-price"' : ''}>
                            <strong>${item.site}:</strong> ₹${item.price.toFixed(2)}
                            ${isBestPrice ? '<span>🏆 Best Deal!</span>' : ''}
                            <a href="${item.url}" target="_blank" class="visit-store">Visit Store</a>
                        </li>
                    `;
                });
                content += '</ul>';
                modalBody.innerHTML = content;

            } catch (err) {
                modalBody.innerHTML = `<p class="error">${err.message}</p>`;
            }
        }
    });

    closeBtn.onclick = () => {
        modal.style.display = "none";
    }
    window.onclick = (event) => {
        if (event.target == modal) {
            modal.style.display = "none";
        }
    }

    loadProducts();
});