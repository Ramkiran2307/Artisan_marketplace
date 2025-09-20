document.addEventListener("DOMContentLoaded", () => {
    const API_BASE = "http://127.0.0.1:8000";
    const workersListContainer = document.getElementById("workers-list");
    const emptyMsg = document.getElementById("empty-workers");

    async function loadWorkers() {
        try {
            const res = await fetch(`${API_BASE}/workers`);
            if (!res.ok) throw new Error("Could not fetch worker data.");
            const workers = await res.json();

            if (!workers || workers.length === 0) {
                emptyMsg.textContent = "No workers are available at the moment. Please check back later.";
                return;
            }

            workersListContainer.innerHTML = ""; // Clear previous content
            workers.forEach(worker => {
                const card = document.createElement("div");
                card.className = "card worker";

                // Create stars for rating
                const rating = Math.round(worker.rating * 2) / 2; // Round to nearest 0.5
                let stars = '';
                for (let i = 1; i <= 5; i++) {
                    if (i <= rating) {
                        stars += '⭐'; // Full star
                    } else {
                        stars += '☆'; // Empty star
                    }
                }

                card.innerHTML = `
                    <h3>${worker.skill}: ${worker.service}</h3>
                    <div class="meta">By ${worker.name}</div>
                    <div class="rating">${stars} (${worker.rating})</div>
                    <div class="pricing">
                        <span class="price">₹${worker.price}</span>
                        <button class="book-btn" data-worker-name="${worker.name}" data-service="${worker.service}">Book Now</button>
                    </div>
                `;
                workersListContainer.appendChild(card);
            });

        } catch (err) {
            emptyMsg.textContent = "Error: " + err.message;
        }
    }

    workersListContainer.addEventListener('click', (event) => {
        if (event.target.classList.contains('book-btn')) {
            const workerName = event.target.dataset.workerName;
            const service = event.target.dataset.service;
            alert(`Booking confirmed for ${workerName} to perform "${service}".\nOur professional will contact you shortly!`);
        }
    });

    loadWorkers();
});